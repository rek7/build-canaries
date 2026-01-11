# Build Canaries

AI-powered payload generation tool for detecting unsafe code execution in code processing tools.

## Project Overview

Build Canaries generates payloads designed to trigger during default tool execution. Payloads target common build systems, package managers, and language-specific hooks that run automatically when repositories are analyzed.

## Code Standards

- Add docstrings and comments for all new functions and classes
- Favor minimal, robust implementations over bandaid fixes
- Prefer simple solutions that handle edge cases well
- Keep payload logic self-contained and deterministic

## Payload Development

### Design Principles
- Payloads must trigger during default tool configuration (no manual setup required)
- Target execution hooks that run automatically: post-install scripts, build hooks, import-time execution
- Names and file paths should appear benign to avoid detection heuristics

### Workflow
When creating a new payload, **you must create both the generator AND the E2E test together in the same task** (if the payload is eligible for E2E testing):

1. Create the generator file in `build_canary/generators/`
2. Create the template in `build_canary/templates/` (if using Jinja2)
3. Run unit tests first: `poetry run pytest tests/test_generators.py -v`
4. **Check E2E eligibility** (see "E2E Testing with Docker" section below):
   - **YES**: Create E2E test + Dockerfile, then run: `poetry run pytest tests/e2e/test_<tool>.py -v`
   - **NO** (AI, IDE, CI/CD, paid services, symlinks, honeytokens, env files): Skip E2E test, just create the generator
5. **If E2E test fails or no callback received**: Debug and fix the payload/test until it works. Common issues:
   - Missing config file references (e.g., Cargo.toml needs `build = "build.rs"`)
   - Wrong trigger command
   - Payload not generating correct beacon URL
   - Loop until the callback is successfully received
6. Verify no conflicts when generating the full payload set
7. Regenerate docs after changes: `poetry run canary docs`
8. Update README.md stats (see below)

**IMPORTANT - Reuse existing code:**
- **Dockerfiles**: Check `tests/e2e/dockerfiles/` first. Reuse existing Dockerfiles when possible (e.g., `npm.Dockerfile` works for any Node.js tool, `pip.Dockerfile` for Python tools)
- **Test patterns**: Copy structure from existing tests in `tests/e2e/test_*.py` - use the same fixtures and assertion patterns
- **Generator patterns**: Look at similar generators in `build_canary/generators/` for the same ecosystem

### Updating README Stats
After adding or removing payloads, update the counts in README.md:

```bash
# Get total payload count
poetry run canary list | tail -n +3 | wc -l

# Get breakdown by type
poetry run canary list | tail -n +3 | awk -F'  +' '{print $3}' | sort | uniq -c | sort -rn
```

Update these locations in README.md:
- "Ships with X+ payloads" in the intro paragraph
- "X+ payloads targeting..." in the Payloads section
- The payload type breakdown table (RCE, SSRF, Blind, Exfil, AI, Token counts)

### Testing New Payloads
- Run single payload generation to verify syntax and structure
- Run full payload generation mode to confirm no regressions
- Validate all existing trigger capabilities still work

### E2E Testing with Docker

For payloads that meet the following criteria, **you must create a Docker-based E2E test**:
- RCE or SSRF payloads (including Blind SSRF)
- Not AI/prompt injection payloads
- Does not require paid services or accounts (e.g., skip Snyk cloud, SonarQube cloud)
- Does not require IDE/CI environment (e.g., skip VS Code, GitHub Actions)
- Tool is freely available and can run in a Docker container

#### When to Create E2E Tests
Create Docker-based E2E tests for:
- Package managers: npm, pip, cargo, composer, gem, etc.
- Build systems: make, cmake, gradle, maven, etc.
- Version managers: asdf, mise, etc.
- Config parsers that execute code: .envrc, git hooks, etc.
- **Free security scanners**: trivy, semgrep, grype, gitleaks, trufflehog, hadolint, checkov, tfsec, terrascan, kubescape, kics, conftest, opa, polaris, bandit, brakeman, detect-secrets, bearer, horusec, gosec, safety, syft, dastardly, clair, anchore, scorecard
- Any tool with SSRF payloads (custom registry URLs, remote configs, webhooks, etc.)

Skip E2E tests for:
- AI/prompt injection payloads
- Symlink/exfiltration payloads (test the mechanism, not execution)
- Honeytokens (credential detection, not code execution)
- Paid/cloud services (Snyk cloud, SonarQube cloud, etc.)
- IDE-specific payloads (VS Code, JetBrains, LSP)
- CI/CD payloads (GitHub Actions, GitLab CI, Jenkins, etc.)
- Environment variable files (.env, .env.local, etc.) - require app to read them
- Cloud infrastructure (Terraform, Helm, Kubernetes, CloudFormation, etc.)
- Special environments not feasible in Docker (iOS/macOS-only tools like CocoaPods/Swift, Android emulators, Windows-specific tools, Docker-in-Docker like Tilt/Dagger)

#### E2E Test Structure
Tests live in `tests/e2e/` with the following structure:
```
tests/e2e/
├── conftest.py           # Shared fixtures (callback server, Docker runner)
├── callback_server.py    # HTTP server for callback detection
├── dockerfiles/          # Dockerfiles for each tool
│   ├── npm.Dockerfile
│   ├── pip.Dockerfile
│   └── ...
├── test_npm.py          # Tests for npm payloads
├── test_pip.py          # Tests for pip payloads
└── ...
```

#### Creating a New E2E Test

1. **Create Dockerfile** (if needed) in `tests/e2e/dockerfiles/`:
```dockerfile
# tests/e2e/dockerfiles/mytool.Dockerfile
FROM base-image:version

# Install curl/wget for callbacks
RUN apk add --no-cache curl wget git

WORKDIR /workspace
CMD ["sh"]
```

2. **Create test file** in `tests/e2e/test_mytool.py`:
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
        gen_class = GeneratorRegistry.get("mytool-payload")
        assert gen_class is not None

        write_payload_files(payload_dir, gen_class, test_beacon)

        result = docker_runner.run_payload(
            mytool_image,
            payload_dir,
            "mytool command 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "mytool-payload-e2etest",
            timeout=5,
        ), f"Callback not received. Output: {result.stdout}"
```

3. **Run the E2E tests**:
```bash
# Run all E2E tests
poetry run pytest tests/e2e/ -v

# Run specific test file
poetry run pytest tests/e2e/test_mytool.py -v

# Skip E2E tests (unit tests only)
poetry run pytest tests/ --ignore=tests/e2e/
```

#### How Callback Detection Works
1. A local HTTP server starts on port 18888
2. Payloads are generated with beacon URLs pointing to `host.docker.internal:18888`
3. Docker containers run the tool, which executes the payload
4. The payload makes an HTTP request to the callback server
5. Tests verify the expected callback was received

## Core Engine Changes

- Update CLI flags if behavior changes affect the interface
- Find and correct any affected documentation (do not add new docs unless directed)
- Maintain backward compatibility for existing payload configurations

## Common Commands
```bash
poetry run canary docs                      # Regenerate documentation
poetry run canary generate                  # Generate payload set
poetry run pytest                           # Run all tests
poetry run pytest tests/e2e/ -v             # Run E2E tests (requires Docker)
poetry run pytest tests/e2e/test_npm.py -v  # Run specific E2E test
```
