"""Build Canaries - Canary payloads for testing unsafe code evaluation."""

__version__ = "1.0.0"

from .beacon import BeaconConfig
from .generator import BaseGenerator, GeneratedFile, MultiFileGenerator, SymlinkGenerator
from .registry import GeneratorRegistry, register
from .output import (
    OutputFormatter,
    FileSystemOutput,
    ZipOutput,
    TarOutput,
    JsonOutput,
    get_formatter,
)

__all__ = [
    "__version__",
    # Beacon
    "BeaconConfig",
    # Generators
    "BaseGenerator",
    "GeneratedFile",
    "MultiFileGenerator",
    "SymlinkGenerator",
    # Registry
    "GeneratorRegistry",
    "register",
    # Output
    "OutputFormatter",
    "FileSystemOutput",
    "ZipOutput",
    "TarOutput",
    "JsonOutput",
    "get_formatter",
]


def load_generators():
    """Load all built-in generators. Call this before using GeneratorRegistry."""
    from . import generators  # noqa: F401
