"""Pre-commit framework payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class PrecommitConfig(BaseGenerator):
    category = "precommit"
    name = "config"
    description = "RCE via pre-commit hooks configuration"
    tags = ["rce", "git", "precommit"]
    template = "precommit/pre-commit-config.yaml.j2"
    output_file = ".pre-commit-config.yaml"

    def trigger_command(self) -> str:
        return "pre-commit run"
