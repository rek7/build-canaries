"""Vendor documentation crawler for discovering and generating missing payloads."""
import asyncio
import subprocess
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin, urlparse

from pydantic import BaseModel, Field

from .registry import GeneratorRegistry


class DiscoveredTools(BaseModel):
    """Structured output for tool discovery."""

    extracted: list[str] = Field(
        description="Package managers, build systems, and config files explicitly mentioned"
    )
    predicted: list[str] = Field(
        description="Related tools likely used but not explicitly mentioned"
    )


async def _crawl_single(crawler, run_config, url: str) -> tuple[str, str | None, list[str]]:
    """Crawl a single page and return its content and links.

    Returns:
        Tuple of (url, markdown_content, internal_links).
    """
    try:
        result = await crawler.arun(url=url, config=run_config)
        if result.success and result.markdown:
            links = []
            if result.links:
                internal_links = result.links.get("internal", [])
                for link_info in internal_links[:20]:
                    link = link_info.get("href", "") if isinstance(link_info, dict) else str(link_info)
                    if link:
                        links.append(link)
            print(f"  Crawled: {url} ({len(result.markdown)} chars)")
            return url, result.markdown, links
        elif not result.success:
            print(f"  Failed: {url} - {result.error_message}")
    except Exception as e:
        print(f"  Error crawling {url}: {e}")
    return url, None, []


async def _crawl_parallel(
    crawler,
    run_config,
    start_url: str,
    base_domain: str,
    max_depth: Optional[int],
    max_concurrent: int = 10,
) -> list[tuple[str, str]]:
    """Crawl pages in parallel using asyncio.

    Args:
        crawler: The AsyncWebCrawler instance.
        run_config: The CrawlerRunConfig to use.
        start_url: Starting URL to crawl.
        base_domain: Base domain to stay within.
        max_depth: Maximum depth (None for unlimited, 0 for single page).
        max_concurrent: Maximum concurrent requests.

    Returns:
        List of (url, markdown) tuples from all crawled pages.
    """
    visited: set[str] = set()
    documents: list[tuple[str, str]] = []
    current_urls = [start_url]
    depth = 0

    while current_urls:
        # Filter out already visited URLs
        urls_to_crawl = [u for u in current_urls if u not in visited]
        if not urls_to_crawl:
            break

        # Mark as visited
        visited.update(urls_to_crawl)

        # Crawl current batch in parallel
        tasks = [_crawl_single(crawler, run_config, url) for url in urls_to_crawl[:max_concurrent]]
        results = await asyncio.gather(*tasks)

        next_urls = []
        for url, markdown, links in results:
            if markdown:
                documents.append((url, markdown))
                # Collect links for next depth level
                if max_depth is None or depth < max_depth:
                    for link in links:
                        full_url = urljoin(url, link)
                        parsed = urlparse(full_url)
                        if parsed.netloc == base_domain and full_url not in visited:
                            next_urls.append(full_url)

        current_urls = list(set(next_urls))  # Dedupe
        depth += 1

        if max_depth is not None and depth > max_depth:
            break

    return documents


def fetch_docs(url: str, max_depth: Optional[int] = None, max_concurrent: int = 10) -> list[tuple[str, str]]:
    """Crawl documentation pages using Crawl4AI with parallel fetching.

    Args:
        url: The documentation URL to start crawling.
        max_depth: Maximum recursion depth (None for unlimited, 0 for single page).
        max_concurrent: Maximum concurrent requests per depth level.

    Returns:
        List of (url, markdown) tuples from all crawled pages.
    """
    async def _crawl():
        from crawl4ai import AsyncWebCrawler
        from crawl4ai.async_configs import BrowserConfig, CrawlerRunConfig

        parsed = urlparse(url)
        base_domain = parsed.netloc

        browser_config = BrowserConfig(
            headless=True,
            text_mode=True,  # Disable images for speed
        )

        run_config = CrawlerRunConfig(
            word_count_threshold=50,
            excluded_tags=["nav", "footer", "aside", "script", "style"],
            exclude_external_links=True,
            cache_mode="BYPASS",
        )

        async with AsyncWebCrawler(config=browser_config) as crawler:
            return await _crawl_parallel(
                crawler, run_config, url, base_domain, max_depth, max_concurrent
            )

    return asyncio.run(_crawl())


async def _extract_tools_single_async(
    markdown: str, url: str, llm, counter: dict
) -> tuple[str, list[str], list[str]]:
    """Extract tools from a single document asynchronously.

    Args:
        markdown: The markdown content to analyze.
        url: Source URL for context.
        llm: The async LLM instance.
        counter: Shared dict for progress tracking.

    Returns:
        Tuple of (url, extracted_tools, predicted_tools).
    """
    structured_llm = llm.with_structured_output(DiscoveredTools)

    prompt = f"""Extract tools from this documentation that could execute code or parse config files.

Source: {url}

EXTRACT only:
- Package managers (npm, pip, Maven, Cargo, Go modules, Composer, Bundler, etc.)
- Build systems (Make, CMake, Gradle, webpack, Bazel, etc.)
- Config files with execution hooks (Dockerfile, Kubernetes YAML, Terraform, Helm, CI configs)

DO NOT include:
- Languages themselves (Python, Java, Go) - only their package managers
- Vendor products, integrations, or SaaS features
- Generic terms like "source code" or "dependencies"

PREDICT additional tools in the same ecosystems.

Documentation:
{markdown[:100_000]}"""

    try:
        result: DiscoveredTools = await asyncio.wait_for(
            structured_llm.ainvoke(prompt), timeout=60
        )
        counter["done"] += 1
        print(f"  [{counter['done']}/{counter['total']}] {url}: {len(result.extracted)} tools")
        return url, result.extracted, result.predicted
    except asyncio.TimeoutError:
        counter["done"] += 1
        print(f"  [{counter['done']}/{counter['total']}] Timeout: {url}")
        return url, [], []
    except Exception as e:
        counter["done"] += 1
        print(f"  [{counter['done']}/{counter['total']}] Error: {url}: {e}")
        return url, [], []


def extract_tools_parallel(
    documents: list[tuple[str, str]],
    weak_model: Optional[str] = None,
    strong_model: Optional[str] = None,
    max_concurrent: int = 100,
) -> tuple[list[str], list[str]]:
    """Extract tools from multiple documents in parallel using asyncio.

    Args:
        documents: List of (url, markdown) tuples.
        weak_model: Model for extraction. Defaults to gpt-5-mini.
        strong_model: Model for deduplication. Defaults to gpt-5.2.
        max_concurrent: Max concurrent LLM requests.

    Returns:
        Tuple of (all_extracted_tools, all_predicted_tools) deduplicated.
    """
    from langchain_openai import ChatOpenAI

    extraction_model = weak_model or "gpt-5-mini"
    llm = ChatOpenAI(model=extraction_model)
    counter = {"done": 0, "total": len(documents)}

    async def run_parallel():
        semaphore = asyncio.Semaphore(max_concurrent)

        async def extract_with_limit(doc: tuple[str, str]):
            async with semaphore:
                url, markdown = doc
                return await _extract_tools_single_async(markdown, url, llm, counter)

        tasks = [extract_with_limit(doc) for doc in documents]
        return await asyncio.gather(*tasks)

    results = asyncio.run(run_parallel())

    all_extracted: set[str] = set()
    all_predicted: set[str] = set()

    for _url, extracted, predicted in results:
        all_extracted.update(extracted)
        all_predicted.update(predicted)

    # Remove predicted tools that were already extracted
    all_predicted -= all_extracted

    # Deduplicate with stronger model
    dedup_model = strong_model or "gpt-5.2"
    dedup_llm = ChatOpenAI(model=dedup_model)

    # Deduplicate with LLM - normalize similar tool names
    raw_tools = list(all_extracted | all_predicted)
    if raw_tools:
        print(f"  Deduplicating {len(raw_tools)} raw tools...")
        deduped = _deduplicate_tools(raw_tools, dedup_llm)
        # Split back into extracted vs predicted based on original sets
        final_extracted = [t for t in deduped if any(t.lower() in e.lower() or e.lower() in t.lower() for e in all_extracted)]
        final_predicted = [t for t in deduped if t not in final_extracted]
        return final_extracted, final_predicted

    return sorted(all_extracted), sorted(all_predicted)


class DeduplicatedTools(BaseModel):
    """Deduplicated and normalized tool list."""

    tools: list[str] = Field(
        description="Deduplicated list of unique tools, normalized to canonical names"
    )


def _deduplicate_tools(tools: list[str], llm) -> list[str]:
    """Use LLM to deduplicate and normalize tool names.

    Args:
        tools: Raw list of tool names (may have duplicates/variants).
        llm: The LLM instance.

    Returns:
        Deduplicated list with canonical names.
    """
    structured_llm = llm.with_structured_output(DeduplicatedTools)

    prompt = f"""Normalize and deduplicate this tool list.

Rules:
- Merge variants: "npm / package.json" → "npm", "Go modules (go.mod)" → "Go modules"
- Use canonical short names
- Remove vendor products (Snyk, Semgrep, etc.)
- Remove languages (Python, Java) - keep only their package managers
- Remove generic terms ("dependencies", "manifests", "lockfiles")

Tools:
{chr(10).join(tools)}"""

    try:
        result: DeduplicatedTools = structured_llm.invoke(prompt)
        return result.tools
    except Exception as e:
        print(f"  Dedup error: {e}")
        return tools  # Fall back to raw list


class ToolCoverage(BaseModel):
    """Tool coverage classification."""

    covered: list[str] = Field(description="Tools with existing payloads")
    missing: list[str] = Field(description="Tools needing new payloads")


def find_missing_payloads(
    tools: list[str], strong_model: Optional[str] = None
) -> tuple[list[str], list[str]]:
    """Use LLM to compare discovered tools against existing payloads.

    Args:
        tools: List of tool names discovered from docs.
        strong_model: Model for coverage analysis. Defaults to gpt-5.2.

    Returns:
        Tuple of (existing_tools, missing_tools).
    """
    if not tools:
        return [], []

    from langchain_openai import ChatOpenAI

    from .beacon import BeaconConfig

    # Get all existing generators info with full context
    generators = GeneratorRegistry.get_all()
    dummy_beacon = BeaconConfig(base_domain="example.com")
    existing_payloads = []
    for g in generators:
        instance = g(dummy_beacon)
        trigger = instance.trigger_command()
        tags = ", ".join(g.tags)
        existing_payloads.append(
            f"- {g.category}-{g.name}: {g.description} | Trigger: {trigger} | File: {g.output_file} | Tags: {tags}"
        )

    existing_list = "\n".join(existing_payloads)
    tools_list = ", ".join(tools)

    coverage_model = strong_model or "gpt-5.2"
    llm = ChatOpenAI(model=coverage_model)
    structured_llm = llm.with_structured_output(ToolCoverage)

    prompt = f"""Classify which tools have existing payload coverage.

Discovered: {tools_list}

Existing payloads:
{existing_list}

Rules:
- "covered" = existing payload targets this tool (fuzzy match OK: "GitHub Actions" matches "github-actions")
- "missing" = no existing payload for this tool"""

    result: ToolCoverage = structured_llm.invoke(prompt)
    # Deduplicate results (LLM sometimes returns duplicates)
    covered = list(dict.fromkeys(result.covered))
    missing = list(dict.fromkeys(result.missing))
    # Remove any tools that appear in both lists (keep in covered)
    missing = [t for t in missing if t not in covered]
    return covered, missing


def _safe_filename(tool: str) -> str:
    """Convert tool name to safe filename."""
    safe_name = tool.lower().replace(" ", "_").replace("-", "_").replace(".", "_")
    return "".join(c for c in safe_name if c.isalnum() or c == "_")


def generate_payloads_batch(tools: list[str], doc_context: str) -> dict[str, str | None]:
    """Use Claude Code CLI to generate payload generators for multiple tools.

    Batches up to 3 tools per Claude Code invocation for efficiency.

    Args:
        tools: List of tool names to generate payloads for.
        doc_context: Documentation context about the tools.

    Returns:
        Dict mapping tool name to generated file path (or None if failed).
    """
    project_root = Path(__file__).parent.parent
    generators_dir = Path(__file__).parent / "generators"
    results: dict[str, str | None] = {}

    # Process in batches of 3
    batch_size = 3
    for i in range(0, len(tools), batch_size):
        batch = tools[i : i + batch_size]
        print(f"\n[discover] Generating payloads for: {', '.join(batch)}")

        # Build file paths for this batch
        tool_files = {}
        for tool in batch:
            safe_name = _safe_filename(tool)
            tool_files[tool] = generators_dir / f"{safe_name}.py"

        # Build prompt for batch
        tools_section = "\n".join(
            f"  - {tool}: create at {path}" for tool, path in tool_files.items()
        )

        prompt = f"""Create new payload generators for these tools in the build-canaries project:

{tools_section}

Context from vendor documentation:
{doc_context[:15000]}

Requirements for EACH generator:
1. Look at existing generators in build_canary/generators/ for the pattern to follow
2. Inherit from BaseGenerator, MultiFileGenerator, or SymlinkGenerator
3. Use the @register decorator
4. Define: category, name, description, tags, output_file
5. Implement trigger_command() to describe how the payload triggers
6. Payload must trigger during default/automatic tool execution (no manual setup)
7. Focus on hooks that run automatically: post-install scripts, build hooks, config files

After creating each file, add its import to build_canary/generators/__init__.py

IMPORTANT: Only create a generator if there's a realistic attack vector. If a tool has no
auto-execution hooks, skip it and explain why. Create separate files for each tool."""

        try:
            proc = subprocess.run(
                ["claude", "-p", prompt, "--dangerously-skip-permissions"],
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=600,  # Longer timeout for batch
            )

            if proc.returncode != 0:
                print(f"  Claude exited with code {proc.returncode}")
                if proc.stderr:
                    print(f"  stderr: {proc.stderr[:500]}")

            # Check which files were created
            for tool, path in tool_files.items():
                if path.exists():
                    results[tool] = str(path)
                    print(f"  Created: {path.name}")
                else:
                    results[tool] = None
                    print(f"  Skipped: {tool} (no viable attack vector)")

        except subprocess.TimeoutExpired:
            print(f"  Timeout generating batch: {batch}")
            for tool in batch:
                results[tool] = None
        except Exception as e:
            print(f"  Error generating batch: {e}")
            for tool in batch:
                results[tool] = None

    return results


def discover_and_generate(
    url: str,
    dry_run: bool = False,
    weak_model: Optional[str] = None,
    strong_model: Optional[str] = None,
    max_depth: Optional[int] = None,
    verbose: bool = True,
) -> dict:
    """Main discovery workflow.

    Args:
        url: Documentation URL to crawl.
        dry_run: If True, only report findings without generating.
        weak_model: Model for extraction. Defaults to gpt-5-mini.
        strong_model: Model for dedup/coverage. Defaults to gpt-5.2.
        max_depth: Maximum crawl depth (None for unlimited, 0 for single page).
        verbose: If True, print progress logs.

    Returns:
        Dict with discovery results.
    """
    results = {
        "url": url,
        "extracted": [],
        "predicted": [],
        "tools_found": [],  # Combined list for backwards compat
        "existing": [],
        "missing": [],
        "generated": [],
        "failed": [],
    }

    # Fetch docs - returns list of (url, markdown) tuples
    documents = fetch_docs(url, max_depth=max_depth)
    total_chars = sum(len(md) for _, md in documents)
    if verbose:
        print(f"\n[discover] Fetched {len(documents)} pages ({total_chars:,} chars) from {url}")

    # Extract tools from each document in parallel
    if verbose:
        print(f"[discover] Analyzing {len(documents)} documents in parallel...")
    extracted, predicted = extract_tools_parallel(
        documents, weak_model=weak_model, strong_model=strong_model
    )
    results["extracted"] = extracted
    results["predicted"] = predicted
    results["tools_found"] = extracted + predicted  # Combined

    if verbose:
        print(f"\n[discover] Found {len(extracted)} target tools:")
        for tool in extracted:
            print(f"  • {tool}")
        print(f"\n[discover] Predicted {len(predicted)} related tools:")
        for tool in predicted:
            print(f"  ◦ {tool}")

    # Find gaps (check both extracted and predicted)
    if verbose:
        print("\n[discover] Checking payload coverage...")
    all_tools = list(set(extracted + predicted))
    existing, missing = find_missing_payloads(all_tools, strong_model=strong_model)
    results["existing"] = existing
    results["missing"] = missing

    if dry_run or not missing:
        return results

    # Generate missing payloads in batches
    if verbose:
        print(f"\n[discover] Generating {len(missing)} missing payloads...")

    # Combine markdown for context (limit to avoid huge prompts)
    combined_markdown = "\n\n---\n\n".join(md for _, md in documents)
    batch_results = generate_payloads_batch(missing, combined_markdown)

    for tool, path in batch_results.items():
        if path:
            results["generated"].append({"tool": tool, "path": path})
        else:
            results["failed"].append(tool)

    return results
