"""Bazel build system payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class BazelRemoteCache(BaseGenerator):
    category = "bazel"
    name = "remote-cache"
    description = "Blind SSRF via Bazel remote cache URL in .bazelrc"
    tags = ["blind-ssrf", "build-system", "bazel"]
    template = "bazel/bazelrc.j2"
    output_file = ".bazelrc"

    def trigger_command(self) -> str:
        return "bazel build"
