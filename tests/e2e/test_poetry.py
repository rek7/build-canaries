"""
End-to-end tests for Poetry payload execution.

These tests verify that Poetry payloads successfully execute and trigger callbacks
when processed by Poetry in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def poetry_image(docker_runner):
    """Build the Poetry Docker image for tests."""
    return docker_runner.build_image("poetry.Dockerfile")


class TestPoetryBuildScript:
    """Test Poetry build.py RCE payload."""

    @requires_docker
    def test_build_script_triggers_callback(
        self,
        poetry_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """poetry build should execute build.py and trigger callback."""
        gen_class = GeneratorRegistry.get("poetry-build-script")
        assert gen_class is not None, "poetry-build-script generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run poetry build in Docker
        result = docker_runner.run_payload(
            poetry_image,
            payload_dir,
            "poetry build 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "poetry-build-script-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestPoetrySource:
    """Test Poetry custom source SSRF payload."""

    @requires_docker
    def test_source_ssrf_triggers_callback(
        self,
        poetry_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """poetry install with custom source should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("poetry-source")
        assert gen_class is not None, "poetry-source generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run poetry install (will try to reach custom source)
        result = docker_runner.run_payload(
            poetry_image,
            payload_dir,
            "poetry install 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "poetry-source-e2etest",
            timeout=10,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"
