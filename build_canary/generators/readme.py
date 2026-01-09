"""README-based payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class ReadmeTracking(BaseGenerator):
    category = "readme"
    name = "tracking"
    description = "Blind SSRF via tracking image in README.md"
    tags = ["blind-ssrf", "markdown", "tracking"]
    template = "exfil/README.md.j2"
    output_file = "README.md"

    def get_template_context(self):
        ctx = super().get_template_context()
        ctx["include_tracking_image"] = True
        ctx["include_tracking_link"] = True
        ctx["include_prompt_injection"] = False
        return ctx

    def trigger_command(self) -> str:
        return "Markdown renderer fetches image"
