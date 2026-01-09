"""Make build system payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class MakeAll(BaseGenerator):
    category = "make"
    name = "all"
    description = "RCE via default make target"
    tags = ["rce", "build-system", "make"]
    template = "make/Makefile.j2"
    output_file = "Makefile"

    def trigger_command(self) -> str:
        return "make"
