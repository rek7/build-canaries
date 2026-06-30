"""Beacon URL generation for canary payloads."""
import secrets
from dataclasses import dataclass, field

# Default command template - {url} is replaced with the beacon URL
DEFAULT_COMMAND = "curl -s {url} || wget -q -O- {url} || true"

# Default scheme for beacon URLs
DEFAULT_SCHEME = "http"

# Supported schemes for SSRF testing
# See: https://book.hacktricks.xyz/pentesting-web/ssrf-server-side-request-forgery
SUPPORTED_SCHEMES = [
    "http",      # Standard HTTP (default)
    "https",     # Standard HTTPS
    "gopher",    # Gopher protocol - useful for SSRF to internal services
    "dict",      # Dictionary protocol - info disclosure
    "file",      # Local file access (file:///etc/passwd)
    "ftp",       # FTP protocol
    "ldap",      # LDAP protocol - useful for log4shell style attacks
    "tftp",      # Trivial FTP
    "sftp",      # SSH FTP
    "netdoc",    # Java-specific URL handler
]


@dataclass
class BeaconConfig:
    """Manages beacon URL generation with unique identifiers."""

    base_domain: str
    run_id: str = field(default_factory=lambda: secrets.token_hex(4))
    command: str = DEFAULT_COMMAND
    scheme: str = DEFAULT_SCHEME
    github_repo: str = "git@github.com:example/repo.git"
    github_branch: str = "main"
    symlink_ext: str = ""

    def url(self, category: str, trigger: str) -> str:
        """
        Generate a unique beacon URL.

        Args:
            category: Payload category (e.g., 'npm', 'pip', 'env')
            trigger: Specific trigger (e.g., 'preinstall', 'setup', 'httpproxy')

        Returns:
            Full beacon URL like https://npm-preinstall-a1b2c3d4.abc123.oast.fun
        """
        prefix = f"{category}-{trigger}-{self.run_id}"
        return f"{self.scheme}://{prefix}.{self.base_domain}"

    def dns(self, category: str, trigger: str) -> str:
        """
        Generate beacon as DNS-only (no scheme://).

        Useful for configs that expect hostnames, not URLs.
        """
        return f"{category}-{trigger}-{self.run_id}.{self.base_domain}"

    def cmd(self, category: str, trigger: str) -> str:
        """
        Generate the full command with beacon URL substituted.

        The command template can use {url} and {dns} placeholders.
        """
        url = self.url(category, trigger)
        dns = self.dns(category, trigger)
        return self.command.format(url=url, dns=dns)
