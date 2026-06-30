"""Husky git hooks payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class HuskyPrecommit(BaseGenerator):
    category = "husky"
    name = "precommit"
    description = "RCE via Husky pre-commit hook"
    tags = ["rce", "git", "husky", "javascript"]
    template = "precommit/husky-precommit.j2"
    output_file = ".husky/pre-commit"
    executable = True

    def trigger_command(self) -> str:
        return "git commit"
