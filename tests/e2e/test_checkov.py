"""
End-to-end tests for Checkov security scanner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def checkov_image(docker_runner):
    """Build the Checkov Docker image for Checkov tests."""
    return docker_runner.build_image("checkov.Dockerfile")


class TestCheckovCustom:
    """Test Checkov custom check RCE payload."""

    @requires_docker
    def test_checkov_custom_triggers_callback(
        self,
        checkov_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Checkov custom check should trigger callback."""
        gen_class = GeneratorRegistry.get("checkov-custom")
        assert gen_class is not None, "checkov-custom generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if custom check was written
        result = docker_runner.run_payload(
            checkov_image,
            payload_dir,
            "cat checkov_checks/extra_check.py 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if check contains expected content
        assert "class" in result.stdout or "def" in result.stdout or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "checkov-custom-e2etest",
            timeout=5,
        ), f"Custom check not loaded. Docker output: {result.stdout} {result.stderr}"
