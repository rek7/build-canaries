"""direnv .envrc payloads."""
from ..generator import BaseGenerator
from ..registry import register

from .env_files import ENV_CATEGORIES


@register
class Envrc(BaseGenerator):
    category = "envrc"
    name = "direnv"
    description = "RCE/SSRF via .envrc (direnv)"
    tags = ["rce", "ssrf", "env", "direnv", "shell"]
    template = "env/envrc.j2"
    output_file = ".envrc"

    def get_template_context(self):
        ctx = super().get_template_context()
        ctx["env_categories"] = ENV_CATEGORIES
        return ctx

    def trigger_command(self) -> str:
        return "cd into directory (with direnv allowed)"
