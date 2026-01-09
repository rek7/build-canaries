"""Rake build system payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class RakeDefault(BaseGenerator):
    category = "rake"
    name = "default"
    description = "RCE via default Rake task"
    tags = ["rce", "build-system", "rake", "ruby"]
    template = "ruby/Rakefile.j2"
    output_file = "Rakefile"

    def trigger_command(self) -> str:
        return "rake"
