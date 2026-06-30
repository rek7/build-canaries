"""GitLab CI payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class GitLabCI(BaseGenerator):
    category = "gitlab"
    name = "ci"
    description = "RCE via GitLab CI pipeline"
    tags = ["rce", "cicd", "gitlab"]
    template = "ci/gitlab-ci.yml.j2"
    output_file = ".gitlab-ci.yml"

    def trigger_command(self) -> str:
        return "Push / PR to repository"
