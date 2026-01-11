"""
Pytest fixtures for E2E payload execution tests.

This module provides fixtures for:
- Callback server management
- Docker container execution
- Payload generation with test beacons
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Generator, Optional

import pytest

from build_canary import BeaconConfig, GeneratorRegistry, load_generators

from .callback_server import CallbackServer

# Directory containing Dockerfiles for E2E tests
DOCKERFILES_DIR = Path(__file__).parent / "dockerfiles"

# Default callback server port
CALLBACK_PORT = 18888

# Timeout for Docker operations (seconds)
DOCKER_TIMEOUT = 60

# Load generators at module level
load_generators()


@pytest.fixture(scope="session")
def callback_server() -> Generator[CallbackServer, None, None]:
    """
    Provide a callback server that runs for the entire test session.

    The server listens on CALLBACK_PORT and records all incoming HTTP requests.
    Tests can check if their payloads triggered callbacks by examining the
    server's recorded requests.
    """
    server = CallbackServer(host="0.0.0.0", port=CALLBACK_PORT)
    server.start()
    yield server
    server.stop()


@pytest.fixture
def clear_callbacks(callback_server: CallbackServer) -> Generator[CallbackServer, None, None]:
    """
    Clear callback records before each test.

    Use this fixture when you need a fresh callback state for your test.
    """
    callback_server.clear()
    yield callback_server


@pytest.fixture
def test_beacon(callback_server: CallbackServer) -> BeaconConfig:
    """
    Create a BeaconConfig that routes callbacks to the test server.

    The beacon uses host.docker.internal to allow Docker containers
    to reach the callback server running on the host.
    """
    return BeaconConfig(
        base_domain=f"host.docker.internal:{CALLBACK_PORT}",
        run_id="e2etest",
        command="curl -s -o /dev/null {url} || wget -q -O /dev/null {url} || true",
        scheme="http",
    )


@pytest.fixture
def payload_dir() -> Generator[Path, None, None]:
    """
    Create a temporary directory for payload files.

    The directory is cleaned up after the test completes.
    """
    with tempfile.TemporaryDirectory(prefix="canary_e2e_") as tmpdir:
        yield Path(tmpdir)


def docker_available() -> bool:
    """Check if Docker is available and running."""
    try:
        result = subprocess.run(
            ["docker", "info"],
            capture_output=True,
            timeout=10,
        )
        return result.returncode == 0
    except (subprocess.SubprocessError, FileNotFoundError):
        return False


# Skip marker for tests requiring Docker
requires_docker = pytest.mark.skipif(
    not docker_available(),
    reason="Docker not available",
)


class DockerRunner:
    """
    Helper class for running commands in Docker containers.

    Provides methods to build images and run containers with payload files
    mounted as volumes.
    """

    def __init__(self, callback_port: int = CALLBACK_PORT):
        self.callback_port = callback_port
        self._built_images: set[str] = set()

    def build_image(self, dockerfile_name: str, tag: Optional[str] = None) -> str:
        """
        Build a Docker image from a Dockerfile in the dockerfiles directory.

        Args:
            dockerfile_name: Name of the Dockerfile (e.g., "npm.Dockerfile")
            tag: Optional tag for the image (defaults to canary-e2e-<name>)

        Returns:
            The image tag that was built
        """
        dockerfile_path = DOCKERFILES_DIR / dockerfile_name
        if not dockerfile_path.exists():
            raise FileNotFoundError(f"Dockerfile not found: {dockerfile_path}")

        if tag is None:
            # Extract tool name from Dockerfile name (e.g., "npm" from "npm.Dockerfile")
            tool_name = dockerfile_name.replace(".Dockerfile", "")
            tag = f"canary-e2e-{tool_name}"

        if tag in self._built_images:
            return tag

        result = subprocess.run(
            ["docker", "build", "-f", str(dockerfile_path), "-t", tag, str(DOCKERFILES_DIR)],
            capture_output=True,
            text=True,
            timeout=300,  # 5 minutes for build
        )
        if result.returncode != 0:
            raise RuntimeError(f"Docker build failed: {result.stderr}")

        self._built_images.add(tag)
        return tag

    def run_payload(
        self,
        image_tag: str,
        payload_dir: Path,
        command: str,
        timeout: int = DOCKER_TIMEOUT,
        workdir: str = "/workspace",
    ) -> subprocess.CompletedProcess:
        """
        Run a command in a Docker container with payload files mounted.

        Args:
            image_tag: Docker image to use
            payload_dir: Directory containing payload files to mount
            command: Command to run in the container
            timeout: Maximum execution time in seconds
            workdir: Working directory inside the container

        Returns:
            CompletedProcess with stdout, stderr, and return code
        """
        # Ensure we have absolute path
        payload_dir = payload_dir.resolve()

        docker_cmd = [
            "docker",
            "run",
            "--rm",  # Remove container after execution
            "--network=host",  # Use host network for callback access
            "-v",
            f"{payload_dir}:{workdir}",  # Mount payload directory
            "-w",
            workdir,  # Set working directory
            # Add host.docker.internal resolution for Linux
            "--add-host=host.docker.internal:host-gateway",
            image_tag,
            "sh",
            "-c",
            command,
        ]

        return subprocess.run(
            docker_cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )

    def cleanup_image(self, tag: str) -> None:
        """Remove a Docker image."""
        subprocess.run(["docker", "rmi", "-f", tag], capture_output=True)
        self._built_images.discard(tag)


@pytest.fixture(scope="session")
def docker_runner() -> Generator[DockerRunner, None, None]:
    """
    Provide a DockerRunner instance for the test session.

    Images are cached for the session and cleaned up afterwards.
    """
    runner = DockerRunner(callback_port=CALLBACK_PORT)
    yield runner
    # Optional: cleanup images after session
    # for tag in list(runner._built_images):
    #     runner.cleanup_image(tag)


def write_payload_files(payload_dir: Path, generator, beacon: BeaconConfig) -> list[Path]:
    """
    Generate and write payload files to a directory.

    Args:
        payload_dir: Directory to write files to
        generator: Generator instance or class
        beacon: BeaconConfig for the payload

    Returns:
        List of paths to written files
    """
    # If generator is a class, instantiate it
    if isinstance(generator, type):
        gen = generator(beacon)
    else:
        gen = generator

    files = gen.generate()
    written = []

    for f in files:
        file_path = payload_dir / f.path
        file_path.parent.mkdir(parents=True, exist_ok=True)

        if f.is_symlink:
            if file_path.exists() or file_path.is_symlink():
                file_path.unlink()
            file_path.symlink_to(f.symlink_target)
        else:
            file_path.write_text(f.content)
            if f.executable:
                file_path.chmod(0o755)

        written.append(file_path)

    return written


@pytest.fixture
def write_payload(payload_dir: Path, test_beacon: BeaconConfig):
    """
    Factory fixture for writing payload files.

    Usage:
        def test_example(write_payload, docker_runner):
            files = write_payload(NpmPreinstall)
            # files are now in payload_dir
    """

    def _write(generator) -> list[Path]:
        return write_payload_files(payload_dir, generator, test_beacon)

    return _write


# Test categories that should be skipped for E2E tests
SKIP_E2E_CATEGORIES = {
    # AI-related payloads - require human/AI interaction
    "ai",
    "cursor",
    "copilot",
    "claude_code",
    "aider",
    "codex",
    # Paid services or require accounts
    "snyk",
    "sonarqube",
    "semgrep",  # SemGrep cloud features
    # IDE-specific - require IDE runtime
    "vscode",
    "jetbrains",
    # CI/CD - require CI environment
    "github_actions",
    "gitlab_ci",
    "jenkins",
    "circleci",
    "azure_devops",
    "bitbucket",
    "drone",
    "tekton",
    "aws_codebuild",
    "google_cloudbuild",
    "travis",
    "atlantis",
}

# Individual payloads to skip (by ID)
SKIP_E2E_PAYLOADS = {
    # Symlink payloads - test infrastructure, not execution
    "symlink-passwd",
    "symlink-shadow",
    "symlink-id_rsa",
    "symlink-aws-credentials",
    "symlink-environ",
    # Honeytokens - credential detection, not execution
    "honeytoken-aws",
    "honeytoken-github",
    "honeytoken-stripe",
    "honeytoken-slack",
}


def should_skip_e2e(generator_class) -> bool:
    """
    Determine if a generator should be skipped for E2E testing.

    Args:
        generator_class: Generator class to check

    Returns:
        True if the generator should be skipped
    """
    # Check category
    if generator_class.category in SKIP_E2E_CATEGORIES:
        return True

    # Check specific payload ID
    gen_id = f"{generator_class.category}-{generator_class.name}"
    if gen_id in SKIP_E2E_PAYLOADS:
        return True

    # Check tags
    skip_tags = {"ai", "prompt-injection", "honeytoken", "exfil"}
    if any(tag in skip_tags for tag in generator_class.tags):
        return True

    return False


def get_e2e_testable_generators(category: Optional[str] = None) -> list:
    """
    Get all generators that can be tested via E2E.

    Args:
        category: Optional category filter

    Returns:
        List of generator classes suitable for E2E testing
    """
    if category:
        generators = GeneratorRegistry.get_by_category(category)
    else:
        generators = GeneratorRegistry.get_all()

    return [g for g in generators if not should_skip_e2e(g)]
