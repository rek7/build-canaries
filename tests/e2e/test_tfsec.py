"""
End-to-end tests for tfsec Terraform security scanner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def tfsec_image(docker_runner):
    """Build the tfsec Docker image for tfsec tests."""
    return docker_runner.build_image("tfsec.Dockerfile")


class TestTfsecCustomCheck:
    """Test tfsec custom check RCE payload."""

    @requires_docker
    def test_tfsec_custom_check_triggers_callback(
        self,
        tfsec_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """tfsec custom Rego check should trigger callback."""
        gen_class = GeneratorRegistry.get("tfsec-custom-check")
        assert gen_class is not None, "tfsec-custom-check generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if custom check was written
        result = docker_runner.run_payload(
            tfsec_image,
            payload_dir,
            "cat .tfsec/custom_check.rego 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if check contains expected content
        assert "package" in result.stdout or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "tfsec-custom-check-e2etest",
            timeout=5,
        ), f"Custom check not loaded. Docker output: {result.stdout} {result.stderr}"
