"""Yarn package manager payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class YarnRegistry(BaseGenerator):
    category = "yarn"
    name = "registry"
    description = "SSRF via custom registry in .yarnrc"
    tags = ["ssrf", "package-manager", "yarn", "javascript", "config"]
    template = "yarn/yarnrc.j2"
    output_file = ".yarnrc"

    def trigger_command(self) -> str:
        return "yarn install"
