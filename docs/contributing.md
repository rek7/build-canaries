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

### 6. Add E2E tests (if applicable)

For payloads targeting freely-available tools that can run in Docker (npm, pip, make, etc.), add an end-to-end test to verify the payload actually executes. **Skip E2E tests for AI payloads, paid services, IDE plugins, and CI/CD platforms.**

Create a test in `tests/e2e/test_mytool.py`:

```python
import pytest
from build_canary import GeneratorRegistry
from .conftest import requires_docker, write_payload_files, DOCKER_TIMEOUT

@pytest.fixture(scope="module")
def mytool_image(docker_runner):
    return docker_runner.build_image("mytool.Dockerfile")

class TestMyToolPayload:
    @requires_docker
    def test_payload_triggers_callback(
        self,
        mytool_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        gen_class = GeneratorRegistry.get("mytool-config")
        write_payload_files(payload_dir, gen_class, test_beacon)

        docker_runner.run_payload(
            mytool_image, payload_dir, "mytool build 2>&1 || true"
        )

        assert clear_callbacks.wait_for_callback("mytool-config-e2etest", timeout=5)
```

If no Dockerfile exists for your tool, create one in `tests/e2e/dockerfiles/mytool.Dockerfile`.

Run E2E tests with:
```bash
poetry run pytest tests/e2e/ -v
```

See `CLAUDE.md` for detailed E2E testing guidelines.

### 7. Regenerate the docs

```bash
poetry run canary docs
```

### 8. Submit a PR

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

## Development

### Running Tests

```bash
# Unit tests (fast, no Docker required)
poetry run pytest tests/test_generators.py

# E2E tests (requires Docker)
poetry run pytest tests/e2e/ -v

# All tests
poetry run pytest

# Run tests for a specific tool
poetry run pytest tests/e2e/test_npm.py -v
```

### How E2E Testing Works

The E2E test suite verifies that payloads actually execute by running them in Docker containers and checking for HTTP callbacks. Both RCE and SSRF payloads are detected the same way:

**Detection Mechanism:**
1. A local HTTP callback server starts on port 18888
2. Payloads are generated with beacon URLs pointing to `http://host.docker.internal:18888/{payload-id}`
3. Docker containers mount the payload files and run the target tool
4. The payload triggers an HTTP request (either via command execution or URL fetch)
5. The callback server records incoming requests
6. Tests verify the expected callback was received

**RCE vs SSRF - Same Detection, Different Trigger:**

| Type | How It Triggers | Example |
|------|-----------------|---------|
| **RCE** | Payload executes a command like `curl {beacon_url}` | `npm preinstall` script runs `curl http://...` |
| **SSRF** | Tool fetches a URL embedded in config | `npm install` fetches from custom registry URL |

Both result in HTTP requests to our callback server. The difference is *who* makes the request:
- **RCE**: Our injected command makes the request
- **SSRF**: The tool itself makes the request to a URL we control

**Why Path-Based URLs:**

Production payloads use subdomain-based URLs (e.g., `http://npm-preinstall-abc.oast.fun`) which require Interactsh's wildcard DNS. For E2E testing, we use path-based URLs (e.g., `http://host.docker.internal:18888/npm-preinstall-e2etest`) because Docker's `host.docker.internal` doesn't support wildcard subdomains.

## Reporting Vulnerabilities Found

If you use Build Canaries to find a vulnerability in a real system:

1. **Follow responsible disclosure** - report to the vendor first
2. **Let us know** (optionally) - we'd love to hear success stories
3. **Consider contributing** - add the payload back to the project

## Questions?

Open an issue or reach out to [@ZeroPathAI](https://github.com/zeropathAI).
