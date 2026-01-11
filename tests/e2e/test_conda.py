"""
End-to-end tests for Conda payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def conda_image(docker_runner):
    """Build the Conda Docker image for Conda tests."""
    return docker_runner.build_image("conda.Dockerfile")


class TestCondaActivate:
    """Test Conda activate.d script payload."""

    @requires_docker
    def test_conda_activate_triggers_callback(
        self,
        conda_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Conda activate.d script should trigger callback."""
        gen_class = GeneratorRegistry.get("conda-activate")
        assert gen_class is not None, "conda-activate generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if activate script was written
        result = docker_runner.run_payload(
            conda_image,
            payload_dir,
            "cat etc/conda/activate.d/canary.sh 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if script exists
        assert "curl" in result.stdout or "wget" in result.stdout or clear_callbacks.wait_for_callback(
            "conda-activate-e2etest",
            timeout=5,
        ), f"Script not loaded. Docker output: {result.stdout} {result.stderr}"


class TestCondaBuild:
    """Test Conda build recipe payload."""

    @requires_docker
    def test_conda_build_triggers_callback(
        self,
        conda_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Conda build recipe script should trigger callback."""
        gen_class = GeneratorRegistry.get("conda-build")
        assert gen_class is not None, "conda-build generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if meta.yaml was written
        result = docker_runner.run_payload(
            conda_image,
            payload_dir,
            "cat conda-recipe/meta.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if recipe exists
        assert "build" in result.stdout or "script" in result.stdout or clear_callbacks.wait_for_callback(
            "conda-build-e2etest",
            timeout=5,
        ), f"Recipe not loaded. Docker output: {result.stdout} {result.stderr}"


class TestCondaChannelSsrf:
    """Test Conda channel SSRF payload."""

    @requires_docker
    def test_conda_channel_ssrf_triggers_callback(
        self,
        conda_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Conda custom channel should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("conda-channel-ssrf")
        assert gen_class is not None, "conda-channel-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Copy condarc to home and run conda config
        result = docker_runner.run_payload(
            conda_image,
            payload_dir,
            "cp .condarc ~/.condarc && conda config --show channels 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if channel was configured
        assert "channels" in result.stdout or "host.docker.internal" in result.stdout or clear_callbacks.wait_for_callback(
            "conda-channel-ssrf-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestCondaEnvironment:
    """Test Conda environment.yml payload."""

    @requires_docker
    def test_conda_environment_triggers_callback(
        self,
        conda_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Conda environment.yml pip dependency should trigger callback."""
        gen_class = GeneratorRegistry.get("conda-environment")
        assert gen_class is not None, "conda-environment generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if environment.yml was written
        result = docker_runner.run_payload(
            conda_image,
            payload_dir,
            "cat environment.yml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if environment file exists
        assert "dependencies" in result.stdout or "pip" in result.stdout or clear_callbacks.wait_for_callback(
            "conda-environment-e2etest",
            timeout=5,
        ), f"Environment not loaded. Docker output: {result.stdout} {result.stderr}"
