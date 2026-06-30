"""GitHub Actions payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class GitHubActionsWorkflow(BaseGenerator):
    category = "github"
    name = "actions"
    description = "RCE via GitHub Actions workflow"
    tags = ["rce", "cicd", "github", "actions"]
    template = "ci/github-actions.yml.j2"
    output_file = ".github/workflows/build.yml"

    def trigger_command(self) -> str:
        return "Push / PR to repository"
