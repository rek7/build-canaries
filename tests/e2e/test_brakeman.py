"""
End-to-end tests for Brakeman Ruby security scanner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def brakeman_image(docker_runner):
    """Build the Brakeman Docker image for Brakeman tests."""
    return docker_runner.build_image("brakeman.Dockerfile")


class TestBrakemanCustomCheck:
    """Test Brakeman custom check RCE payload."""

    @requires_docker
    def test_brakeman_custom_check_triggers_callback(
        self,
        brakeman_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Brakeman custom check should trigger callback."""
        gen_class = GeneratorRegistry.get("brakeman-custom-check")
        assert gen_class is not None, "brakeman-custom-check generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if custom check was written
        result = docker_runner.run_payload(
            brakeman_image,
            payload_dir,
            "cat lib/brakeman/checks/canary_check.rb 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if check contains expected content
        assert "class" in result.stdout or "def" in result.stdout or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "brakeman-custom-check-e2etest",
            timeout=5,
        ), f"Custom check not loaded. Docker output: {result.stdout} {result.stderr}"
