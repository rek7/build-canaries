"""ESLint linter payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class EslintConfig(BaseGenerator):
    category = "eslint"
    name = "config"
    description = "RCE via JavaScript execution in .eslintrc.js"
    tags = ["rce", "linter", "eslint", "javascript"]
    template = "linters/eslintrc.js.j2"
    output_file = ".eslintrc.js"

    def trigger_command(self) -> str:
        return "eslint ."
