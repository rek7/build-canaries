"""Gitpod cloud dev environment payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class GitpodTasks(BaseGenerator):
    category = "gitpod"
    name = "tasks"
    description = "RCE via Gitpod tasks"
    tags = ["rce", "cloud", "gitpod"]
    template = "cloud/gitpod.yml.j2"
    output_file = ".gitpod.yml"

    def trigger_command(self) -> str:
        return "Open in Gitpod"
