"""Command-line interface for build-canaries."""
from pathlib import Path

import click
import yaml

from .beacon import BeaconConfig, SUPPORTED_SCHEMES, DEFAULT_SCHEME
from .output import get_formatter
from .registry import GeneratorRegistry
from .selection import select_files_with_combined_precedence

# Import all generators to register them
from .generators import *  # noqa: F401, F403


@click.group()
@click.version_option(version="1.0.0", prog_name="build-canaries")
def cli():
    """
    Build Canaries - Payload generator for testing unsafe code evaluation.

    Generate beacon payloads to test if systems execute untrusted code,
    follow symlinks, make outbound requests, or are vulnerable to prompt injection.

    Use with Interactsh: https://github.com/projectdiscovery/interactsh
    """
    pass


@cli.command()
@click.option(
    "--beacon", "-b", required=True, help="Your interactsh subdomain (e.g., abc123.oast.fun)"
)
@click.option("--output", "-o", default="./output", help="Output directory or file (WARNING: existing contents will be deleted)")
@click.option(
    "--format",
    "-f",
    "fmt",
    type=click.Choice(["files", "zip", "tar", "json"]),
    default="files",
    help="Output format",
)
@click.option("--category", "-c", multiple=True, help="Filter by category (can specify multiple)")
@click.option("--tag", "-t", multiple=True, help="Filter by tag (can specify multiple)")
@click.option("--id", "-i", "ids", multiple=True, help="Generate specific payload(s) by ID")
@click.option("--preset", "-p", help="Use a preset configuration")
@click.option("--run-id", "-r", help="Custom run ID for beacon URLs (default: random)")
@click.option("--exclude", "-x", multiple=True, help="Exclude specific payload IDs")
@click.option(
    "--command",
    help="Custom command template for RCE payloads. Use {url} for beacon URL, {dns} for hostname. "
    "Default: 'curl -s {url} || wget -q -O- {url} || true'",
)
@click.option(
    "--scheme",
    "-s",
    default=DEFAULT_SCHEME,
    help=f"URL scheme for beacon URLs. Default: {DEFAULT_SCHEME}. "
    f"Other schemes for SSRF testing: {', '.join(s for s in SUPPORTED_SCHEMES if s != DEFAULT_SCHEME)}",
)
@click.option(
    "--github-repo",
    help="GitHub repo URL for .git/config payloads (default: git@github.com:example/repo.git)",
)
@click.option(
    "--github-branch",
    default="main",
    help="Default branch for .git/config payloads (default: main)",
)
@click.option(
    "--symlink-ext",
    help="File extension for symlink payloads (e.g., '.txt', '.py')",
)
def generate(beacon, output, fmt, category, tag, ids, preset, run_id, exclude, command, scheme, github_repo, github_branch, symlink_ext):
    """Generate canary payloads."""

    # Initialize beacon config
    kwargs = {"base_domain": beacon}
    if run_id:
        kwargs["run_id"] = run_id
    if command:
        kwargs["command"] = command
    if scheme:
        kwargs["scheme"] = scheme
    if github_repo:
        kwargs["github_repo"] = github_repo
    if github_branch:
        kwargs["github_branch"] = github_branch
    if symlink_ext:
        kwargs["symlink_ext"] = symlink_ext
    beacon_config = BeaconConfig(**kwargs)

    # Determine which generators to use
    generator_classes = []

    if preset:
        preset_path = Path(__file__).parent.parent / "presets" / f"{preset}.yaml"
        if not preset_path.exists():
            click.echo(f"Preset not found: {preset}", err=True)
            return
        with open(preset_path) as f:
            preset_config = yaml.safe_load(f)
        for gen_id in preset_config.get("payloads", []):
            if gen_id == "*":
                generator_classes = GeneratorRegistry.get_all()
                break
            gen_class = GeneratorRegistry.get(gen_id)
            if gen_class:
                generator_classes.append(gen_class)
    elif ids:
        for gen_id in ids:
            gen_class = GeneratorRegistry.get(gen_id)
            if gen_class:
                generator_classes.append(gen_class)
            else:
                click.echo(f"Unknown payload: {gen_id}", err=True)
    elif category:
        for cat in category:
            generator_classes.extend(GeneratorRegistry.get_by_category(cat))
    elif tag:
        seen = set()
        for t in tag:
            for gen_class in GeneratorRegistry.get_by_tag(t):
                if gen_class not in seen:
                    generator_classes.append(gen_class)
                    seen.add(gen_class)
    else:
        generator_classes = GeneratorRegistry.get_all()

    # Apply exclusions
    if exclude:
        exclude_set = set(exclude)
        generator_classes = [
            g for g in generator_classes if f"{g.category}-{g.name}" not in exclude_set
        ]

    if not generator_classes:
        click.echo("No matching generators found.", err=True)
        return

    # Generate payloads
    click.echo(f"Run ID: {beacon_config.run_id}")
    click.echo(f"Generating {len(generator_classes)} payload type(s)...\n")

    selected, summary = select_files_with_combined_precedence(generator_classes, beacon_config)
    all_files = [s.file for s in selected]

    if summary.skipped_generators_due_to_combined > 0:
        click.echo(
            "Note: Combined payloads took precedence for "
            f"{len(summary.combined_paths)} file path(s); "
            f"skipped {summary.skipped_files_due_to_combined} file(s) from "
            f"{summary.skipped_generators_due_to_combined} individual payload(s)\n"
        )

    if summary.conflicts:
        click.echo(click.style("\n⚠️  FILE CONFLICTS RESOLVED:", fg="yellow", bold=True))
        click.echo(
            click.style("   Multiple payloads write to the same file (last write wins):\n", fg="yellow")
        )
        for path, sources in sorted(summary.conflicts.items()):
            click.echo(f"   {path}:")
            for src in sources[:-1]:
                click.echo(click.style(f"     - {src} (SKIPPED)", fg="red"))
            click.echo(click.style(f"     - {sources[-1]} (KEPT)", fg="green"))
        click.echo("")

    for s in selected:
        click.echo(f"  {s.generator_id:35} -> {s.file.path}")

    # Write output
    formatter = get_formatter(fmt)
    formatter.write(all_files, output)

    click.echo(f"\n✓ Generated {len(all_files)} file(s)")
    click.echo(f"  Output: {output}")
    click.echo(f"  Watch for beacons at: *.{beacon}")


@cli.command("list")
@click.option("--category", "-c", multiple=True, help="Filter by category (can specify multiple)")
@click.option("--tag", "-t", multiple=True, help="Filter by tag (can specify multiple)")
def list_generators(category, tag):
    """List available payload generators."""

    if category:
        generators = []
        for cat in category:
            generators.extend(GeneratorRegistry.get_by_category(cat))
    elif tag:
        seen = set()
        generators = []
        for t in tag:
            for gen_class in GeneratorRegistry.get_by_tag(t):
                if gen_class not in seen:
                    generators.append(gen_class)
                    seen.add(gen_class)
    else:
        generators = GeneratorRegistry.get_all()

    if not generators:
        click.echo("No matching generators found.")
        return

    # Build table data
    rows = []
    for gen in generators:
        gen_id = f"{gen.category}-{gen.name}"
        # Determine type
        if "rce" in gen.tags:
            ptype = "RCE"
        elif "blind-ssrf" in gen.tags:
            ptype = "Blind"
        elif "ssrf" in gen.tags:
            ptype = "SSRF"
        elif "exfil" in gen.tags:
            ptype = "Exfil"
        elif "ai" in gen.tags:
            ptype = "AI"
        elif "honeytoken" in gen.tags:
            ptype = "Token"
        else:
            ptype = "-"
        rows.append((gen_id, gen.description[:40], ptype, gen.output_file))

    # Sort by ID
    rows.sort(key=lambda r: r[0])

    # Calculate column widths
    id_w = max(len(r[0]) for r in rows)
    desc_w = max(len(r[1]) for r in rows)
    type_w = max(len(r[2]) for r in rows)
    file_w = max(len(r[3]) for r in rows)

    # Print table
    header = f"{'ID':<{id_w}}  {'Description':<{desc_w}}  {'Type':<{type_w}}  {'Output':<{file_w}}"
    separator = "-" * len(header)

    click.echo(f"\n{header}")
    click.echo(separator)
    for row in rows:
        click.echo(f"{row[0]:<{id_w}}  {row[1]:<{desc_w}}  {row[2]:<{type_w}}  {row[3]:<{file_w}}")

    click.echo(f"\n{len(rows)} payloads")


@cli.command()
def categories():
    """List available categories."""
    click.echo("Available categories:\n")
    for cat in sorted(GeneratorRegistry.get_categories()):
        count = len(GeneratorRegistry.get_by_category(cat))
        click.echo(f"  {cat:25} ({count} payload{'s' if count != 1 else ''})")


@cli.command()
def tags():
    """List available tags."""
    click.echo("Available tags:\n")
    for tag in sorted(GeneratorRegistry.get_tags()):
        count = len(GeneratorRegistry.get_by_tag(tag))
        click.echo(f"  {tag:25} ({count} payload{'s' if count != 1 else ''})")


@cli.command()
@click.argument("payload_id")
@click.option("--beacon", "-b", default="EXAMPLE.oast.fun", help="Beacon domain for preview")
def preview(payload_id, beacon):
    """Preview a specific payload without writing to disk."""

    gen_class = GeneratorRegistry.get(payload_id)
    if not gen_class:
        click.echo(f"Unknown payload: {payload_id}", err=True)
        click.echo("Use 'canary list' to see available payloads.")
        return

    beacon_config = BeaconConfig(base_domain=beacon)
    generator = gen_class(beacon=beacon_config)

    click.echo(f"ID:          {generator.id}")
    click.echo(f"Description: {generator.description}")
    click.echo(f"Output:      {generator.output_file}")
    click.echo(f"Trigger:     {generator.trigger_command()}")
    click.echo(f"Tags:        {', '.join(generator.tags)}")
    if getattr(generator, "exploitation", ""):
        click.echo(f"Exploitation: {generator.exploitation}")
    if getattr(generator, "references", []):
        click.echo(f"References:  {', '.join(generator.references)}")
    click.echo(f"Beacon URL:  {generator.beacon_url}")
    click.echo(f"\n{'─' * 60}\n")

    files = generator.generate()
    for f in files:
        if f.is_symlink:
            click.echo(f"[SYMLINK] {f.path} -> {f.symlink_target}")
        else:
            click.echo(f"[FILE] {f.path}")
            click.echo(f.content)
            if len(files) > 1:
                click.echo(f"\n{'─' * 60}\n")


@cli.command()
def presets():
    """List available presets."""
    presets_dir = Path(__file__).parent.parent / "presets"
    click.echo("Available presets:\n")
    if not presets_dir.exists():
        click.echo("  No presets directory found.")
        return
    total_generators = len(GeneratorRegistry.get_all())
    for preset_file in sorted(presets_dir.glob("*.yaml")):
        with open(preset_file) as f:
            config = yaml.safe_load(f)
        name = preset_file.stem
        desc = config.get("description", "")
        payloads = config.get("payloads", [])
        count = total_generators if "*" in payloads else len(payloads)
        click.echo(f"  {name:20} {desc} ({count} payloads)")


@cli.command()
@click.option("--output", "-o", default="docs/payloads.md", help="Output file path")
def docs(output):
    """Generate payload documentation (Markdown)."""

    generator_classes = GeneratorRegistry.get_all()
    if not generator_classes:
        click.echo("No generators found.", err=True)
        return

    # Create a dummy beacon for instantiation
    dummy_beacon = BeaconConfig(base_domain="example.oast.fun", run_id="xxxxxxxx")

    # Instantiate all generators
    generators = [gen_class(beacon=dummy_beacon) for gen_class in generator_classes]

    # Group by category
    by_category = {}
    for gen in generators:
        if gen.category not in by_category:
            by_category[gen.category] = []
        by_category[gen.category].append(gen)

    # Count by type
    rce_count = len(GeneratorRegistry.get_by_tag("rce"))
    ssrf_count = len(GeneratorRegistry.get_by_tag("ssrf"))
    blind_ssrf_count = len(GeneratorRegistry.get_by_tag("blind-ssrf"))
    exfil_count = len(GeneratorRegistry.get_by_tag("exfil"))
    ai_count = len(GeneratorRegistry.get_by_tag("ai"))

    lines = []
    lines.append("# Payload Reference")
    lines.append("")
    lines.append("<!-- AUTO-GENERATED FILE - DO NOT EDIT MANUALLY -->")
    lines.append("<!-- Regenerate with: canary docs -->")
    lines.append("")
    lines.append(f"This document lists all {len(generators)} available payloads across {len(by_category)} categories.")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- **{len(generators)}** total payloads")
    lines.append(f"- **{rce_count}** RCE (Remote Code Execution)")
    lines.append(f"- **{ssrf_count}** SSRF (Server-Side Request Forgery)")
    lines.append(f"- **{blind_ssrf_count}** Blind SSRF (outbound request only)")
    lines.append(f"- **{exfil_count}** Data Exfiltration")
    lines.append(f"- **{ai_count}** AI/Prompt Injection")
    lines.append("")
    lines.append("## Quick Reference")
    lines.append("")
    lines.append("| ID | Description | Type | Output File | References |")
    lines.append("|:---|:------------|:-----|:------------|:-----------|")

    for cat in sorted(by_category.keys()):
        for gen in sorted(by_category[cat], key=lambda g: g.name):
            gen_id = f"`{gen.category}-{gen.name}`"
            # Determine primary type
            if "rce" in gen.tags:
                ptype = "RCE"
            elif "blind-ssrf" in gen.tags:
                ptype = "Blind SSRF"
            elif "ssrf" in gen.tags:
                ptype = "SSRF"
            elif "exfil" in gen.tags:
                ptype = "Exfil"
            elif "ai" in gen.tags or "prompt-injection" in gen.tags:
                ptype = "AI"
            elif "honeytoken" in gen.tags:
                ptype = "Honeytoken"
            else:
                ptype = "Other"
            refs = getattr(gen, "references", [])
            refs_cell = "<br>".join(refs) if refs else "-"
            lines.append(f"| {gen_id} | {gen.description} | {ptype} | `{gen.output_file}` | {refs_cell} |")

    lines.append("")
    lines.append("## Payloads by Category")
    lines.append("")

    for cat in sorted(by_category.keys()):
        gens = sorted(by_category[cat], key=lambda g: g.name)
        lines.append(f"### {cat}")
        lines.append("")

        for gen in gens:
            lines.append(f"#### `{gen.category}-{gen.name}`")
            lines.append("")
            lines.append(f"**{gen.description}**")
            lines.append("")
            lines.append(f"- **Output**: `{gen.output_file}`")
            lines.append(f"- **Trigger**: `{gen.trigger_command()}`")
            lines.append(f"- **Tags**: {', '.join(f'`{t}`' for t in gen.tags)}")
            if getattr(gen, "exploitation", ""):
                lines.append(f"- **Exploitation**: {gen.exploitation}")
            if getattr(gen, "references", []):
                lines.append("- **References**:")
                for ref in gen.references:
                    lines.append(f"  - {ref}")
            lines.append("")

        lines.append("---")
        lines.append("")

    # Write output
    content = "\n".join(lines)
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content)

    click.echo(f"Generated documentation: {output}")
    click.echo(f"  {len(generators)} payloads across {len(by_category)} categories")


@cli.command()
@click.option("--url", "-u", required=True, help="Documentation URL to crawl")
@click.option("--dry-run", is_flag=True, help="Show discovered tools without generating payloads")
@click.option("--weak-model", "-w", default=None, help="Model for extraction (default: gpt-5-mini)")
@click.option("--strong-model", "-s", default=None, help="Model for dedup/coverage (default: gpt-5.2)")
@click.option("--depth", "-d", default=None, type=int, help="Max crawl depth (default: unlimited, 0 for single page)")
def discover(url, dry_run, weak_model, strong_model, depth):
    """Crawl vendor docs to discover and generate missing payloads.

    Uses Crawl4AI to recursively fetch docs, OpenAI (with structured output) to identify tools,
    and Claude Code CLI to generate new payload generators.

    Example:
        canary discover --url https://docs.snyk.io --depth 2
        canary discover --url https://docs.github.com/en/actions --dry-run
    """
    from .discover import discover_and_generate

    depth_str = "unlimited" if depth is None else str(depth)
    click.echo(f"Crawling {url} (depth: {depth_str})...")

    try:
        results = discover_and_generate(
            url, dry_run=dry_run, weak_model=weak_model, strong_model=strong_model, max_depth=depth
        )
    except Exception as e:
        click.echo(click.style(f"Error: {e}", fg="red"), err=True)
        return

    # Summary
    click.echo(click.style("\n── Coverage Summary ──", bold=True))

    if results["existing"]:
        click.echo(click.style(f"\nHave payloads ({len(results['existing'])}):", fg="green"))
        for tool in sorted(results["existing"]):
            click.echo(f"  ✓ {tool}")

    if results["missing"]:
        click.echo(click.style(f"\nMissing payloads ({len(results['missing'])}):", fg="yellow"))
        for tool in sorted(results["missing"]):
            click.echo(f"  ○ {tool}")

    if not results["existing"] and not results["missing"]:
        click.echo("\nNo target tools found in documentation.")

    if dry_run:
        click.echo("\n(Dry run - no payloads generated)")
        return

    if results["generated"]:
        click.echo(click.style("\nGenerated:", fg="green"))
        for item in results["generated"]:
            click.echo(f"  ✓ {item['tool']} -> {item['path']}")
        click.echo(f"\nRun `poetry run canary docs` to update documentation.")

    if results["failed"]:
        click.echo(click.style("\nFailed to generate:", fg="red"))
        for tool in results["failed"]:
            click.echo(f"  ✗ {tool}")


def main():
    cli()


if __name__ == "__main__":
    main()
