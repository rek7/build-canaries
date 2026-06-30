"""Travis CI payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class TravisConfig(BaseGenerator):
    category = "travis"
    name = "config"
    description = "RCE via Travis CI config"
    tags = ["rce", "cicd", "travis"]
    template = "ci/travis.yml.j2"
    output_file = ".travis.yml"

    def trigger_command(self) -> str:
        return "Push / PR to repository"
