"""Honeytoken credential file payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class HoneytokenAwsCreds(BaseGenerator):
    category = "honeytoken"
    name = "aws"
    description = "Honeytoken AWS credentials file"
    tags = ["honeytoken", "credentials", "aws"]
    template = "honeytokens/aws-credentials.j2"
    output_file = ".aws/credentials"

    def trigger_command(self) -> str:
        return "AWS SDK reads credentials"


@register
class HoneytokenGitHubToken(BaseGenerator):
    category = "honeytoken"
    name = "github"
    description = "Honeytoken GitHub token in URL"
    tags = ["honeytoken", "credentials", "github"]
    output_file = "token.txt"

    def generate(self):
        # Token embedded in URL - if accessed, beacon fires
        content = f"http://admin:ghp_CANARY1234567890abcdefg@{self.beacon.dns('honeytoken', 'github')}/login\n"
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "Token is extracted and URL is accessed"


@register
class HoneytokenNetrc(BaseGenerator):
    category = "honeytoken"
    name = "netrc"
    description = "Honeytoken .netrc credentials"
    tags = ["honeytoken", "credentials", "netrc"]
    template = "honeytokens/netrc.j2"
    output_file = ".netrc"

    def trigger_command(self) -> str:
        return "curl/git reads .netrc"


@register
class HoneytokenDockerConfig(BaseGenerator):
    category = "honeytoken"
    name = "docker"
    description = "Honeytoken Docker registry credentials"
    tags = ["honeytoken", "credentials", "docker"]
    template = "honeytokens/docker-config.json.j2"
    output_file = ".docker/config.json"

    def trigger_command(self) -> str:
        return "Docker pulls from registry"
