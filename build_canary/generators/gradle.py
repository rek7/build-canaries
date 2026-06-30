"""Gradle build system payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class GradleBuild(BaseGenerator):
    category = "gradle"
    name = "build"
    description = "RCE via Groovy code in build.gradle"
    tags = ["rce", "build-system", "gradle", "java", "groovy"]
    template = "gradle/build.gradle.j2"
    output_file = "build.gradle"

    def trigger_command(self) -> str:
        return "gradle build"
