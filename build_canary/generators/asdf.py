"""asdf version manager payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class AsdfToolVersions(BaseGenerator):
    category = "asdf"
    name = "tool-versions"
    description = "Version pinning via .tool-versions (triggers plugin installs)"
    tags = ["config", "version-manager", "asdf"]
    output_file = ".tool-versions"

    def generate(self):
        # Note: asdf itself doesn't execute code, but plugin installation might
        content = f"""# asdf tool versions
# Plugin installation may trigger network requests
nodejs 18.19.0
python 3.11.0
ruby 3.2.0
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "asdf install"


@register
class AsdfRc(BaseGenerator):
    category = "asdf"
    name = "asdfrc"
    description = "Configuration via .asdfrc"
    tags = ["config", "version-manager", "asdf"]
    output_file = ".asdfrc"

    def generate(self):
        content = f"""# asdf configuration
legacy_version_file = yes
use_release_candidates = no
always_keep_download = no
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "asdf commands in project directory"
