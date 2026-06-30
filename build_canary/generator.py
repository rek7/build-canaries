"""Base generator class for all payload types."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from jinja2 import Environment, PackageLoader, select_autoescape

from .beacon import BeaconConfig


# Initialize Jinja2 environment
_env = Environment(
    loader=PackageLoader("build_canary", "templates"),
    autoescape=select_autoescape(),
    trim_blocks=True,
    lstrip_blocks=True,
    keep_trailing_newline=True,
)


@dataclass
class GeneratedFile:
    """Represents a generated file."""

    path: str  # Relative path (e.g., "package.json" or ".github/workflows/build.yml")
    content: str  # File content
    executable: bool = False  # Whether file should be executable
    is_symlink: bool = False  # Whether this is a symlink
    symlink_target: str = ""  # Target if symlink


class BaseGenerator(ABC):
    """
    Base class for all payload generators.

    Subclasses must define:
        - category: str (e.g., "npm", "pip", "gradle")
        - name: str (e.g., "preinstall", "setup", "build")
        - description: str
        - tags: List[str]
        - template: str (template file path) OR override generate()
        - output_file: str (output filename)

    Optional metadata:
        - exploitation: str (how it is commonly triggered)
        - references: List[str] (links to advisories/docs)
    """

    category: str = ""
    name: str = ""
    description: str = ""
    tags: list[str] = []
    template: str = ""
    output_file: str = ""
    executable: bool = False
    exploitation: str = ""
    references: list[str] = []

    def __init__(self, beacon: BeaconConfig):
        self.beacon = beacon

    @property
    def id(self) -> str:
        """Unique identifier for this generator."""
        return f"{self.category}-{self.name}"

    @property
    def beacon_url(self) -> str:
        """Primary beacon URL for this payload."""
        return self.beacon.url(self.category, self.name)

    @property
    def beacon_dns(self) -> str:
        """Primary beacon as DNS hostname."""
        return self.beacon.dns(self.category, self.name)

    @property
    def beacon_command(self) -> str:
        """Full command with beacon URL substituted."""
        return self.beacon.cmd(self.category, self.name)

    def get_template_context(self) -> dict[str, Any]:
        """
        Get context for template rendering.

        Override to add custom variables.
        """
        return {
            "beacon": self.beacon,
            "beacon_url": self.beacon_url,
            "beacon_dns": self.beacon_dns,
            "beacon_command": self.beacon_command,
            "category": self.category,
            "name": self.name,
        }

    def generate(self) -> list[GeneratedFile]:
        """
        Generate payload file(s).

        Returns list of GeneratedFile objects.
        Override for multi-file or special payloads.
        """
        if not self.template:
            raise NotImplementedError(f"{self.id} must define template or override generate()")

        template = _env.get_template(self.template)
        content = template.render(**self.get_template_context())

        return [
            GeneratedFile(
                path=self.output_file,
                content=content,
                executable=self.executable,
            )
        ]

    @abstractmethod
    def trigger_command(self) -> str:
        """Command that triggers this payload."""
        pass

    def to_dict(self) -> dict[str, Any]:
        """Metadata about this generator."""
        d: dict[str, Any] = {
            "id": self.id,
            "category": self.category,
            "name": self.name,
            "description": self.description,
            "tags": self.tags,
            "output_file": self.output_file,
            "trigger_command": self.trigger_command(),
            "beacon_url": self.beacon_url,
        }
        if self.exploitation:
            d["exploitation"] = self.exploitation
        if self.references:
            d["references"] = self.references
        return d


class MultiFileGenerator(BaseGenerator):
    """
    Base class for generators that produce multiple files.

    Subclasses should override generate() to return multiple GeneratedFile objects.
    """

    pass


class SymlinkGenerator(BaseGenerator):
    """
    Base class for symlink-based payloads.
    """

    symlink_target: str = ""

    def generate(self) -> list[GeneratedFile]:
        output_path = self.output_file
        if self.beacon.symlink_ext:
            output_path = self.output_file + self.beacon.symlink_ext
        return [
            GeneratedFile(
                path=output_path,
                content="",
                is_symlink=True,
                symlink_target=self.symlink_target,
            )
        ]
