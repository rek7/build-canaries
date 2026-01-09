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
- When creating a payload ensure test case(s) is created as wel

### Workflow
1. Verify no conflicts when generating the full payload set
2. If conflicts exist, consolidate into a single payload that preserves all trigger capabilities
3. Test payloads trigger directly without extra setup
4. Regenerate docs after changes: `poetry run canary docs`
5. Update README.md stats (see below)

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

## Core Engine Changes

- Update CLI flags if behavior changes affect the interface
- Find and correct any affected documentation (do not add new docs unless directed)
- Maintain backward compatibility for existing payload configurations

## Common Commands
```bash
poetry run canary docs      # Regenerate documentation
poetry run canary generate  # Generate payload set
poetry run pytest           # Run all tests
```