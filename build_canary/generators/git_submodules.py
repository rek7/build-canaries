"""Git submodule payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class GitSubmodule(BaseGenerator):
    category = "git"
    name = "submodule"
    description = "Blind SSRF via malicious submodule URL"
    tags = ["blind-ssrf", "git", "submodule"]
    template = "git/gitmodules.j2"
    output_file = ".gitmodules"

    def trigger_command(self) -> str:
        return "git clone --recurse-submodules"
