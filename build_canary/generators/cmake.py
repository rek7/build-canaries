"""CMake build system payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class CMakeExec(BaseGenerator):
    category = "cmake"
    name = "exec"
    description = "RCE via execute_process in CMakeLists.txt"
    tags = ["rce", "build-system", "cmake"]
    template = "cmake/CMakeLists.txt.j2"
    output_file = "CMakeLists.txt"

    def trigger_command(self) -> str:
        return "cmake ."
