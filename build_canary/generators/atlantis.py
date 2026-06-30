"""Atlantis CI/CD payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class AtlantisWorkflow(BaseGenerator):
    category = "atlantis"
    name = "workflow"
    description = "RCE via custom Atlantis workflow"
    tags = ["rce", "cicd", "atlantis", "terraform"]
    template = "ci/atlantis.yaml.j2"
    output_file = "atlantis.yaml"

    def trigger_command(self) -> str:
        return "PR triggers Atlantis plan"
