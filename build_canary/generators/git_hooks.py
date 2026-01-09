"""Git hook payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class GitPreCommit(BaseGenerator):
    category = "git"
    name = "pre-commit"
    description = "RCE via git pre-commit hook"
    tags = ["rce", "git", "hooks"]
    template = "git/pre-commit.j2"
    output_file = ".git/hooks/pre-commit"
    executable = True

    def trigger_command(self) -> str:
        return "git commit"


@register
class GitPostCheckout(BaseGenerator):
    category = "git"
    name = "post-checkout"
    description = "RCE via git post-checkout hook"
    tags = ["rce", "git", "hooks"]
    template = "git/post-checkout.j2"
    output_file = ".git/hooks/post-checkout"
    executable = True

    def trigger_command(self) -> str:
        return "git checkout / git clone"


@register
class GitPrePush(BaseGenerator):
    category = "git"
    name = "pre-push"
    description = "RCE via git pre-push hook"
    tags = ["rce", "git", "hooks"]
    template = "git/pre-push.j2"
    output_file = ".git/hooks/pre-push"
    executable = True

    def trigger_command(self) -> str:
        return "git push"
