<p align="center">
  <img src="static/logo.png" alt="Build Canaries" width="200">
</p>

<h1 align="center">Build Canaries</h1>

<p align="center">
  <a href="https://pypi.org/project/build-canaries/"><img src="https://img.shields.io/pypi/v/build-canaries" alt="PyPI"></a>
  <a href="https://github.com/rek7/build-canaries/blob/main/LICENSE"><img src="https://img.shields.io/github/license/rek7/build-canaries" alt="License"></a>
  <a href="https://github.com/rek7/build-canaries/stargazers"><img src="https://img.shields.io/github/stars/rek7/build-canaries" alt="Stars"></a>
</p>

<p align="center">
  Detect unsafe code execution in any system that processes untrusted repositories.<br>
  For bug bounty hunters, red teams, and security researchers.
</p>

<p align="center">
  <a href="#installation">Installation</a> •
  <a href="#quick-start">Quick Start</a> •
  <a href="docs/library-usage.md">Library</a> •
  <a href="docs/payloads.md">Payloads</a> •
  <a href="docs/contributing.md">Contributing</a>
</p>

---

Any tool that clones, scans, builds, or processes a repository is a potential target. Build Canaries generates beacon payloads that exploit implicit build hooks, package scripts, and config files that trigger code execution or network requests. These are behaviors organizations integrate without fully understanding.

Ships with [349 payloads](docs/payloads.md) out of the box. Point it at a target's documentation and it will autonomously crawl, identify coverage gaps, then generate and test missing payloads.

## How It Works

```mermaid
flowchart LR
    subgraph phase1 [" "]
        direction TB
        A1[/"Target Docs"/]
        A2["Identify attack surface"]
        A3["Identify coverage gaps"]
        A4["AI generates payloads"]
        A1 --> A2 --> A3 --> A4
    end

    subgraph phase2 [" "]
        direction TB
        B1[("Payload Library")]
        B2["canary generate"]
        B3[/"package.json, Makefile, ..."/]
        B1 --> B2 --> B3
    end

    subgraph phase3 [" "]
        direction TB
        C1["Push to target"]
        C2["Target processes repo"]
        C3["Beacon received"]
        C1 --> C2 --> C3
    end

    phase1 -.->|optional| phase2
    phase2 --> phase3
```

### Payload Development Lifecycle

New payloads are automatically tested before being added to the library:

```mermaid
flowchart LR
    subgraph dev ["Development"]
        direction TB
        D1[/"CLAUDE.md guidelines"/]
        D2["Create generator"]
        D3["Create template"]
        D1 --> D2 --> D3
    end

    subgraph test ["E2E Testing"]
        direction TB
        T1["Docker container"]
        T2["Run target tool"]
        T3["HTTP callback received?"]
        T1 --> T2 --> T3
    end

    subgraph result [" "]
        direction TB
        R1{"Pass?"}
        R2["Add to library"]
        R3["Fix payload"]
        R1 -->|Yes| R2
        R1 -->|No| R3
    end

    dev --> test
    test --> result
    R3 -.-> dev
```

## Origin

Build Canaries was created at [ZeroPath](https://zeropath.com) after we caught an attempted attack against our SAST platform. We built this tool to systematically test our own infrastructure and discovered that many common dev tools (package managers, linters, even other security scanners) would execute code or make network requests when processing untrusted repositories. We expanded the tool well beyond our internal needs to cover the full range of repository processing risks.

## Installation

Requires Python 3.10+

```bash
pip install build-canaries
```

Or from source:

```bash
git clone https://github.com/rek7/build-canaries
cd build-canaries
pip install -e .
```

## Quick Start

### 1. Get a Beacon Subdomain

Use [Interactsh](https://github.com/projectdiscovery/interactsh) to receive callbacks:

```bash
# Install
go install -v github.com/projectdiscovery/interactsh/cmd/interactsh-client@latest

# Run (note your subdomain)
interactsh-client

# Output:
# [INF] Listing 1 payload for OOB Testing
# [INF] abc123xyz.oast.fun    <-- This is your subdomain
```

Or use the web interface: https://app.interactsh.com

### 2. Generate Payloads

```bash
# Generate all payloads
canary generate --beacon abc123xyz.oast.fun

# Generate specific categories
canary generate --beacon abc123xyz.oast.fun --category npm --category pip

# Use a preset
canary generate --beacon abc123xyz.oast.fun --preset minimal

# Output as zip
canary generate --beacon abc123xyz.oast.fun --format zip --output payloads.zip
```

### 3. Deploy and Watch

Deploy the generated files to your target system and watch for beacons:

```
[npm-preinstall-a1b2c3d4] Received HTTP request from 203.0.113.42
[symlink-environ-a1b2c3d4] Received DNS lookup from 198.51.100.7
```

The beacon prefix tells you exactly what triggered.

## CLI Reference

> ⚠️ **Warning:** The `--output` option will **delete and replace** existing contents. Always specify a dedicated directory.

```bash
canary generate --beacon abc123.oast.fun                  # Generate all payloads
canary generate --beacon abc123.oast.fun --category npm   # Specific category
canary generate --beacon abc123.oast.fun --preset minimal # Use a preset
canary generate --beacon abc123.oast.fun --format zip     # Output as zip

canary list                                               # List payloads
canary presets                                            # List presets
canary preview npm-preinstall --beacon example.oast.fun   # Preview a payload

canary discover --url https://docs.example.com --dry-run  # Discover tools from vendor docs
```

Run `canary generate --help` for all options including custom URL schemes, commands, and symlink extensions.

## Testing a New Tool

**Before testing any code processing tool**, run discover against its documentation to ensure payload coverage for all ecosystems it analyzes.

> **Setup:** Requires `OPENAI_API_KEY` and `claude` CLI. Run `./scripts/install-discover.sh` or `poetry install && poetry run playwright install chromium`.

```bash
# 1. Check what the tool scans and what payloads you're missing
canary discover --url https://docs.snyk.io --depth 2 --dry-run

# 2. Generate missing payloads automatically
canary discover --url https://docs.snyk.io --depth 2

# 3. Generate your payload set with the new coverage
canary generate --beacon abc123.oast.fun
```

This is the recommended workflow because tools often support ecosystems you wouldn't expect. A "Python linter" might also parse `package.json`, `Makefile`, or Docker configs.

### Discover Options

```bash
canary discover --url <docs-url> --dry-run              # Show gaps without generating
canary discover --url <docs-url> --depth 0              # Single page only
canary discover --url <docs-url> --depth 2              # Limit crawl depth
canary discover --url <docs-url> --weak-model gpt-5.2   # Stronger extraction model
canary discover --url <docs-url> --strong-model o3      # Stronger dedup/coverage model
```

## Library Usage

Build Canaries can also be used as a Python library for programmatic payload generation. See the **[library documentation](docs/library-usage.md)** for API reference, custom generators, and examples.

## Payloads

349 payloads targeting CI/CD, package managers, build tools, security scanners, IDEs, AI assistants, and more.

| Type | Count | Description |
|------|-------|-------------|
| RCE | 218 | Command/code execution via build hooks, scripts, configs |
| SSRF | 88 | Server-side request forgery via registry URLs, callbacks |
| Blind | 27 | Blind SSRF/exfil via DNS, remote includes |
| Exfil | 26 | Data exfiltration via symlinks, env exposure |
| AI | 14 | Prompt injection targeting AI coding assistants |
| Token | 4 | Honeytokens for credential theft detection |

See **[docs/payloads.md](docs/payloads.md)** for the full list.

## Self-Hosting

For sensitive engagements, [self-host Interactsh](https://github.com/projectdiscovery/interactsh#interactsh-server). Custom domains are recommended for AI testing since default `*.oast.fun` domains may be recognized as security infrastructure.

## Contributing

See **[docs/contributing.md](docs/contributing.md)** for guidelines on adding payloads, generators, and running tests.
