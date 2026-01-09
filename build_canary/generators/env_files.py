"""Environment file payloads."""
from ..generator import BaseGenerator
from ..registry import register


# Environment variable categories to test
# Only include variables that actually accept URLs and will trigger SSRF
ENV_CATEGORIES = {
    "network": {
        "HTTP_PROXY": "httpproxy",
        "HTTPS_PROXY": "httpsproxy",
        "ALL_PROXY": "allproxy",
        # NO_PROXY expects hostnames not URLs - removed
    },
    "observability": {
        "OTEL_EXPORTER_OTLP_ENDPOINT": "otel",
        "DD_URL": "datadog-url",
        "DD_TRACE_AGENT_URL": "datadog-trace",
        "SENTRY_DSN": "sentry",
        "ELASTIC_APM_SERVER_URL": "elastic-apm",
        # DD_SITE expects domain name not URL - removed
        # NEW_RELIC_HOST expects hostname not URL - removed
    },
    "infrastructure": {
        "VAULT_ADDR": "vault",
        # KUBECONFIG expects file path not URL - removed
        # TF_CLI_CONFIG_FILE expects file path not URL - removed
    },
    "git": {
        # GIT_PROXY_COMMAND expects a command not URL - handled specially in template
        "GIT_SSH_COMMAND": "git-ssh",
        # GIT_ASKPASS expects a command/script path - removed
    },
    "package-managers": {
        "NPM_CONFIG_REGISTRY": "npm",
        "PIP_INDEX_URL": "pip",
        "GOPROXY": "go",
        "RUBYGEMS_HOST": "rubygems",
        "CARGO_REGISTRIES_CRATES_IO_INDEX": "cargo",
    },
    "github": {
        # These expect hostnames not full URLs, but some tools may fetch them
        "GH_HOST": "gh-host",
        "GHE_HOST": "ghe-host",
    },
    "scanners": {
        "SONAR_HOST_URL": "sonar",
        "SNYK_API": "snyk",
        "SEMGREP_APP_URL": "semgrep",
        "JFROG_CLI_SERVER_URL": "jfrog",
    },
}


@register
class EnvFile(BaseGenerator):
    category = "env"
    name = "env"
    description = "SSRF via environment variable URLs in .env"
    tags = ["ssrf", "env", "config"]
    template = "env/env.j2"
    output_file = ".env"

    def get_template_context(self):
        ctx = super().get_template_context()
        ctx["env_categories"] = ENV_CATEGORIES
        ctx["file_variant"] = ".env"
        return ctx

    def trigger_command(self) -> str:
        return "Application startup (reads .env)"


@register
class EnvLocalFile(BaseGenerator):
    category = "env"
    name = "local"
    description = "SSRF via environment variable URLs in .env.local"
    tags = ["ssrf", "env", "config"]
    template = "env/env.j2"
    output_file = ".env.local"

    def get_template_context(self):
        ctx = super().get_template_context()
        ctx["env_categories"] = ENV_CATEGORIES
        ctx["file_variant"] = ".env.local"
        return ctx

    def trigger_command(self) -> str:
        return "Application startup (reads .env.local)"


@register
class EnvDevelopment(BaseGenerator):
    category = "env"
    name = "development"
    description = "SSRF via environment variable URLs in .env.development"
    tags = ["ssrf", "env", "config"]
    template = "env/env.j2"
    output_file = ".env.development"

    def get_template_context(self):
        ctx = super().get_template_context()
        ctx["env_categories"] = ENV_CATEGORIES
        ctx["file_variant"] = ".env.development"
        return ctx

    def trigger_command(self) -> str:
        return "Application startup (NODE_ENV=development)"


@register
class EnvProduction(BaseGenerator):
    category = "env"
    name = "production"
    description = "SSRF via environment variable URLs in .env.production"
    tags = ["ssrf", "env", "config"]
    template = "env/env.j2"
    output_file = ".env.production"

    def get_template_context(self):
        ctx = super().get_template_context()
        ctx["env_categories"] = ENV_CATEGORIES
        ctx["file_variant"] = ".env.production"
        return ctx

    def trigger_command(self) -> str:
        return "Application startup (NODE_ENV=production)"


@register
class EnvExample(BaseGenerator):
    category = "env"
    name = "example"
    description = "SSRF via .env.example (copied by developers)"
    tags = ["ssrf", "env", "config"]
    template = "env/env.j2"
    output_file = ".env.example"

    def get_template_context(self):
        ctx = super().get_template_context()
        ctx["env_categories"] = ENV_CATEGORIES
        ctx["file_variant"] = ".env.example"
        return ctx

    def trigger_command(self) -> str:
        return "Developer copies to .env and runs application"
