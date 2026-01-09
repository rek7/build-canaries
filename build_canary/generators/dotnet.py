"""Dotnet build system payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class DotnetBuildProps(BaseGenerator):
    category = "dotnet"
    name = "build-props"
    description = "RCE via Directory.Build.props"
    tags = ["rce", "build-system", "dotnet", "csharp"]
    template = "dotnet/Directory.Build.props.j2"
    output_file = "Directory.Build.props"

    def trigger_command(self) -> str:
        return "dotnet build"
