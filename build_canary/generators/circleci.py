"""CircleCI payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class CircleCIConfig(BaseGenerator):
    category = "circleci"
    name = "config"
    description = "RCE via CircleCI config"
    tags = ["rce", "cicd", "circleci"]
    template = "ci/circleci.yml.j2"
    output_file = ".circleci/config.yml"

    def trigger_command(self) -> str:
        return "Push / PR to repository"
