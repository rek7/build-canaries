"""Ruby gems package manager payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class RubyGemfile(BaseGenerator):
    category = "ruby"
    name = "gemfile"
    description = "SSRF via git source in Gemfile"
    tags = ["ssrf", "package-manager", "ruby", "bundler"]
    template = "ruby/Gemfile.j2"
    output_file = "Gemfile"

    def trigger_command(self) -> str:
        return "bundle install"


@register
class RubyGemspec(BaseGenerator):
    category = "ruby"
    name = "gemspec"
    description = "RCE via gemspec execution"
    tags = ["rce", "package-manager", "ruby"]
    template = "ruby/gemspec.j2"
    output_file = "canary.gemspec"

    def trigger_command(self) -> str:
        return "gem build canary.gemspec"
