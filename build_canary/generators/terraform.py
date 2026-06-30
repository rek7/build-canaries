"""Terraform IaC payloads."""
from ..generator import BaseGenerator
from ..registry import register


@register
class TerraformExternal(BaseGenerator):
    category = "terraform"
    name = "external"
    description = "RCE via external data source"
    tags = ["rce", "iac", "terraform"]
    template = "iac/main.tf.j2"
    output_file = "main.tf"

    def trigger_command(self) -> str:
        return "terraform plan / terraform apply"
