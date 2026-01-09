# Contributing to Build Canaries

We welcome contributions! Here's how you can help.

## Suggesting New Payloads

The best way to suggest a new payload is to [open an issue](https://github.com/zeropathAI/build-canaries/issues/new) with:

1. **Attack vector**: What tool/system does this target?
2. **Trigger mechanism**: How does the payload get executed?
3. **Impact**: What can an attacker achieve (RCE, SSRF, data exfil)?
4. **Example**: A minimal example of the malicious config/code
5. **References**: Links to documentation or CVEs if applicable

## Adding a New Payload

### 1. Create the generator

Add a new file in `build_canary/generators/`:

```python
# build_canary/generators/mytool.py
from ..generator import BaseGenerator
from ..registry import register

@register
class MyToolPayload(BaseGenerator):
    category = "mytool"
    name = "config"
    description = "RCE via mytool config file"
    tags = ["rce", "build-system", "mytool"]
    exploitation = "Explain how this is triggered in real systems (shell prompts, IDEs, CI, etc.)"
    references = ["https://example.com/advisory", "https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-XXXX-YYYY"]
    template = "mytool/config.j2"  # or override generate()
    output_file = ".mytool.yml"

    def trigger_command(self) -> str:
        return "mytool build"
```

### 2. Create the template

Add a Jinja2 template in `build_canary/templates/mytool/`:

```jinja2
# build_canary/templates/mytool/config.j2
hooks:
  pre-build:
    - curl -s {{ beacon_url }} || true
```

### 3. Register the module

Add the import to `build_canary/generators/__init__.py`:

```python
from . import mytool
```

### 4. Add to presets

Update relevant preset files in `presets/` (e.g., `presets/build-systems.yaml`).

### 5. Test your payload

```bash
# Preview the generated output
poetry run canary preview mytool-config --beacon test.oast.fun

# Generate to filesystem
poetry run canary generate --beacon test.oast.fun --id mytool-config
```

### 6. Regenerate the docs

```bash
poetry run canary docs
```

### 7. Submit a PR

Include in your PR:
- Clear description of the attack vector
- Example of how to trigger the payload
- Any real-world tools/systems affected

## Code Style

We use standard Python tooling:

```bash
# Format code
poetry run black .

# Lint
poetry run ruff check .

# Type check
poetry run mypy build_canary/
```

## Generator Types

### `BaseGenerator`
For single-file payloads using a Jinja2 template.

### `MultiFileGenerator`
For payloads that generate multiple files. Override `generate()` to return multiple `GeneratedFile` objects.

### `SymlinkGenerator`
For symlink-based payloads. Set `symlink_target` to the target path.

## Optional Metadata Fields

Generators can optionally define:

- `exploitation` (`str`): a short note describing common real-world trigger paths (e.g., IDEs running `git status` in a subdirectory).
- `references` (`list[str]`): links to advisories, vendor docs, blog posts, or CVEs.

These show up in `canary preview` output and in `docs/payloads.md` (including the Quick Reference table `References` column).

## Template Variables

These variables are available in all templates:

| Variable | Description |
|----------|-------------|
| `beacon` | The `BeaconConfig` object |
| `beacon_url` | Primary beacon URL (e.g., `http://npm-preinstall-xxx.domain.com`) |
| `beacon_dns` | Beacon as DNS hostname (no `http://`) |
| `category` | Payload category |
| `name` | Payload name |

You can add custom variables by overriding `get_template_context()`.

## Reporting Vulnerabilities Found

If you use Build Canaries to find a vulnerability in a real system:

1. **Follow responsible disclosure** - report to the vendor first
2. **Let us know** (optionally) - we'd love to hear success stories
3. **Consider contributing** - add the payload back to the project

## Questions?

Open an issue or reach out to [@ZeroPathAI](https://github.com/zeropathAI).
