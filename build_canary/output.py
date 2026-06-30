"""Output formatters for generated payloads."""
import json
import shutil
import stat
import tarfile
import zipfile
from abc import ABC, abstractmethod
from io import BytesIO
from pathlib import Path

from .generator import GeneratedFile


class OutputFormatter(ABC):
    """Base class for output formatters."""

    @abstractmethod
    def write(self, files: list[GeneratedFile], destination: str) -> None:
        """Write generated files to destination."""
        pass


class FileSystemOutput(OutputFormatter):
    """Write files directly to filesystem."""

    def write(self, files: list[GeneratedFile], destination: str) -> None:
        dest_path = Path(destination)
        # Clear existing destination for clean output
        if dest_path.exists():
            if dest_path.is_dir():
                shutil.rmtree(dest_path)
            else:
                dest_path.unlink()
        dest_path.mkdir(parents=True, exist_ok=True)

        for f in files:
            file_path = dest_path / f.path
            file_path.parent.mkdir(parents=True, exist_ok=True)

            if f.is_symlink:
                if file_path.exists() or file_path.is_symlink():
                    file_path.unlink()
                file_path.symlink_to(f.symlink_target)
            else:
                file_path.write_text(f.content)
                if f.executable:
                    file_path.chmod(0o755)


class ZipOutput(OutputFormatter):
    """Write files to a zip archive."""

    def write(self, files: list[GeneratedFile], destination: str) -> None:
        dest_path = Path(destination)
        if dest_path.exists():
            if dest_path.is_dir():
                shutil.rmtree(dest_path)
            else:
                dest_path.unlink()
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in files:
                zip_info = zipfile.ZipInfo(f.path)
                if f.is_symlink:
                    # Set Unix symlink mode: S_IFLNK (0o120000) | permissions (0o777)
                    zip_info.external_attr = (stat.S_IFLNK | 0o777) << 16
                    # The "content" of a symlink entry is the target path
                    zf.writestr(zip_info, f.symlink_target)
                else:
                    # Set Unix file mode with executable bit if needed
                    mode = 0o755 if f.executable else 0o644
                    zip_info.external_attr = (stat.S_IFREG | mode) << 16
                    zf.writestr(zip_info, f.content)


class TarOutput(OutputFormatter):
    """Write files to a tar.gz archive."""

    def write(self, files: list[GeneratedFile], destination: str) -> None:
        dest_path = Path(destination)
        if dest_path.exists():
            if dest_path.is_dir():
                shutil.rmtree(dest_path)
            else:
                dest_path.unlink()
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        with tarfile.open(destination, "w:gz") as tf:
            for f in files:
                if f.is_symlink:
                    info = tarfile.TarInfo(name=f.path)
                    info.type = tarfile.SYMTYPE
                    info.linkname = f.symlink_target
                    tf.addfile(info)
                else:
                    data = f.content.encode("utf-8")
                    info = tarfile.TarInfo(name=f.path)
                    info.size = len(data)
                    if f.executable:
                        info.mode = 0o755
                    else:
                        info.mode = 0o644
                    tf.addfile(info, BytesIO(data))


class JsonOutput(OutputFormatter):
    """Output as JSON (for programmatic use)."""

    def write(self, files: list[GeneratedFile], destination: str) -> None:
        output = {
            "files": [
                {
                    "path": f.path,
                    "content": f.content if not f.is_symlink else None,
                    "executable": f.executable,
                    "is_symlink": f.is_symlink,
                    "symlink_target": f.symlink_target if f.is_symlink else None,
                }
                for f in files
            ]
        }

        if destination == "-":
            print(json.dumps(output, indent=2))
        else:
            dest_path = Path(destination)
            if dest_path.exists():
                if dest_path.is_dir():
                    shutil.rmtree(dest_path)
                else:
                    dest_path.unlink()
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            dest_path.write_text(json.dumps(output, indent=2))


def get_formatter(format_type: str) -> OutputFormatter:
    """Get output formatter by type."""
    formatters = {
        "files": FileSystemOutput(),
        "zip": ZipOutput(),
        "tar": TarOutput(),
        "json": JsonOutput(),
    }
    return formatters.get(format_type, FileSystemOutput())
