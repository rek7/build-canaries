# Library Usage

```python
import build_canary

build_canary.load_generators()  # Load built-in payload generators
beacon = build_canary.BeaconConfig(base_domain="abc123.oast.fun")

# Generate all payloads
for gen_class in build_canary.GeneratorRegistry.get_all():
    for f in gen_class(beacon=beacon).generate():
        print(f.path, f.content)

# Filter by category or tag
npm_gens = build_canary.GeneratorRegistry.get_by_category("npm")
rce_gens = build_canary.GeneratorRegistry.get_by_tag("rce")

# Get specific generator
gen = build_canary.GeneratorRegistry.get("npm-preinstall")

# Write output
files = [f for g in npm_gens for f in g(beacon=beacon).generate()]
build_canary.FileSystemOutput().write(files, "./output")
build_canary.ZipOutput().write(files, "./payloads.zip")
```

## BeaconConfig

| Parameter | Type | Description |
|-----------|------|-------------|
| `base_domain` | `str` | Your Interactsh subdomain |
| `run_id` | `str` | Optional custom run ID (default: random 8-char hex) |
| `command` | `str` | Custom command template with `{url}` or `{dns}` placeholders |
| `scheme` | `str` | URL scheme for beacon URLs (default: `http`) |
| `github_repo` | `str` | GitHub repo URL for .git/config payloads |
| `github_branch` | `str` | Default branch for .git/config payloads (default: `main`) |
| `symlink_ext` | `str` | File extension for symlink payloads (e.g., `.py`) |

```python
beacon = build_canary.BeaconConfig(base_domain="abc123.oast.fun", run_id="test001")
beacon.url("npm", "preinstall")  # -> "http://npm-preinstall-test001.abc123.oast.fun"
beacon.dns("npm", "preinstall")  # -> "npm-preinstall-test001.abc123.oast.fun"
```

## GeneratorRegistry

| Method | Description |
|--------|-------------|
| `get(id)` | Get generator by ID (e.g., `"npm-preinstall"`) |
| `get_all()` | Get all generators |
| `get_by_category(cat)` | Filter by category |
| `get_by_tag(tag)` | Filter by tag |
| `get_categories()` | List categories |
| `get_tags()` | List tags |

## GeneratedFile

| Attribute | Type | Description |
|-----------|------|-------------|
| `path` | `str` | Relative file path |
| `content` | `str` | File content |
| `executable` | `bool` | chmod +x |
| `is_symlink` | `bool` | Is symlink |
| `symlink_target` | `str` | Symlink target |

## Output Formatters

`FileSystemOutput`, `ZipOutput`, `TarOutput`, `JsonOutput` - all have `.write(files, destination)`.

## Custom Generators

```python
@build_canary.register
class MyPayload(build_canary.BaseGenerator):
    category = "custom"
    name = "my-payload"
    description = "My custom payload"
    tags = ["rce"]
    exploitation = "Explain how this payload is typically triggered in real systems"
    references = ["https://example.com/writeup"]
    output_file = "payload.sh"
    executable = True

    def generate(self):
        # self.beacon_url -> "http://custom-my-payload-xxx.abc123.oast.fun"
        # self.beacon_dns -> "custom-my-payload-xxx.abc123.oast.fun"
        return [build_canary.GeneratedFile(
            path=self.output_file,
            content=f"#!/bin/bash\ncurl -s {self.beacon_url}",
            executable=True,
        )]

    def trigger_command(self) -> str:
        return "./payload.sh"

# Use it (registered as "{category}-{name}")
gen = build_canary.GeneratorRegistry.get("custom-my-payload")
files = gen(beacon=beacon).generate()
```

## Optional Generator Metadata

Generators may also define:

- `exploitation`: a short description of real-world trigger paths / social engineering.
- `references`: a list of links (docs, CVEs, writeups).

These are included in `to_dict()` (when set), shown by `canary preview`, and rendered into `docs/payloads.md`.
