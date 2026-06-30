"""NuGet package manager payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class NugetConfig(BaseGenerator):
    category = "nuget"
    name = "config"
    description = "SSRF via custom NuGet source"
    tags = ["ssrf", "package-manager", "nuget", "dotnet", "csharp"]
    template = "dotnet/nuget.config.j2"
    output_file = "nuget.config"

    def trigger_command(self) -> str:
        return "dotnet restore"
