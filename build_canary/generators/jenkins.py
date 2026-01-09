"""Jenkins payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class JenkinsPipeline(BaseGenerator):
    category = "jenkins"
    name = "pipeline"
    description = "RCE via Jenkinsfile pipeline"
    tags = ["rce", "cicd", "jenkins"]
    template = "ci/Jenkinsfile.j2"
    output_file = "Jenkinsfile"

    def trigger_command(self) -> str:
        return "Push / PR to repository"
