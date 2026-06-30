"""Maven build system payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class MavenPom(BaseGenerator):
    category = "maven"
    name = "pom"
    description = "RCE via Maven exec plugin in pom.xml"
    tags = ["rce", "build-system", "maven", "java"]
    template = "maven/pom.xml.j2"
    output_file = "pom.xml"

    def trigger_command(self) -> str:
        return "mvn compile"
