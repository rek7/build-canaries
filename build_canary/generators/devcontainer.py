"""Dev container payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class DevContainer(BaseGenerator):
    category = "devcontainer"
    name = "postcreate"
    description = "RCE via devcontainer postCreateCommand"
    tags = ["rce", "container", "devcontainer", "vscode", "codespaces"]
    template = "containers/devcontainer.json.j2"
    output_file = ".devcontainer/devcontainer.json"

    def trigger_command(self) -> str:
        return "Open in VS Code Dev Container / GitHub Codespaces"
