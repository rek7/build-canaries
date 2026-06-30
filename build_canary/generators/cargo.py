"""Rust Cargo package manager payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class CargoBuildScript(BaseGenerator):
    category = "cargo"
    name = "build"
    description = "RCE via Cargo build.rs script"
    tags = ["rce", "package-manager", "cargo", "rust"]
    template = "cargo/build.rs.j2"
    output_file = "build.rs"

    def trigger_command(self) -> str:
        return "cargo build"
