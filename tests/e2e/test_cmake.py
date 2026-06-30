"""
End-to-end tests for CMake payload execution.

These tests verify that CMake payloads successfully execute and trigger callbacks
when processed by CMake in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def cmake_image(docker_runner):
    """Build the CMake Docker image for tests."""
    return docker_runner.build_image("cmake.Dockerfile")


class TestCMakeExec:
    """Test CMake execute_process RCE payload."""

    @requires_docker
    def test_cmake_triggers_callback(
        self,
        cmake_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """cmake should execute execute_process and trigger callback."""
        gen_class = GeneratorRegistry.get("cmake-exec")
        assert gen_class is not None, "cmake-exec generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run cmake in Docker
        result = docker_runner.run_payload(
            cmake_image,
            payload_dir,
            "cmake . 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "cmake-exec-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
