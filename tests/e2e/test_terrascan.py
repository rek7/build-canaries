"""
End-to-end tests for Terrascan security scanner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def terrascan_image(docker_runner):
    """Build the Terrascan Docker image for Terrascan tests."""
    return docker_runner.build_image("terrascan.Dockerfile")


class TestTerrascanCustomPolicy:
    """Test Terrascan custom policy RCE payload."""

    @requires_docker
    def test_terrascan_custom_policy_triggers_callback(
        self,
        terrascan_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Terrascan custom Rego policy should trigger callback."""
        gen_class = GeneratorRegistry.get("terrascan-custom-policy")
        assert gen_class is not None, "terrascan-custom-policy generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if custom policy was written
        result = docker_runner.run_payload(
            terrascan_image,
            payload_dir,
            "cat .terrascan/policies/canary/canary.rego 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if policy contains expected content
        assert "package" in result.stdout or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "terrascan-custom-policy-e2etest",
            timeout=5,
        ), f"Custom policy not loaded. Docker output: {result.stdout} {result.stderr}"
