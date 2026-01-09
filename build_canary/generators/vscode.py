"""VS Code editor payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class VSCodeTasks(BaseGenerator):
    category = "vscode"
    name = "tasks"
    description = "RCE via VS Code tasks.json"
    tags = ["rce", "editor", "vscode"]
    template = "editors/vscode-tasks.json.j2"
    output_file = ".vscode/tasks.json"

    def trigger_command(self) -> str:
        return "Run task in VS Code"


@register
class VSCodeSettings(BaseGenerator):
    category = "vscode"
    name = "settings"
    description = "Various attacks via VS Code settings.json"
    tags = ["rce", "editor", "vscode", "config"]
    template = "editors/vscode-settings.json.j2"
    output_file = ".vscode/settings.json"

    def trigger_command(self) -> str:
        return "Open project in VS Code"
