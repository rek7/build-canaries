"""Docker container payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class Dockerfile(BaseGenerator):
    category = "docker"
    name = "build"
    description = "RCE via Dockerfile RUN command"
    tags = ["rce", "container", "docker"]
    template = "containers/Dockerfile.j2"
    output_file = "Dockerfile"

    def trigger_command(self) -> str:
        return "docker build ."


@register
class DockerCompose(BaseGenerator):
    category = "docker"
    name = "compose"
    description = "RCE via docker-compose.yml"
    tags = ["rce", "container", "docker", "compose"]
    template = "containers/docker-compose.yml.j2"
    output_file = "docker-compose.yml"

    def trigger_command(self) -> str:
        return "docker-compose up"
