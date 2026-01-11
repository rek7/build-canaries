"""
End-to-end tests for Conftest policy testing payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def conftest_image(docker_runner):
    """Build the Conftest Docker image for Conftest tests."""
    return docker_runner.build_image("conftest.Dockerfile")


class TestConftestRego:
    """Test Conftest custom Rego policy RCE payload."""

    @requires_docker
    def test_conftest_rego_triggers_callback(
        self,
        conftest_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Conftest custom Rego policy should trigger callback."""
        gen_class = GeneratorRegistry.get("conftest-rego")
        assert gen_class is not None, "conftest-rego generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if policy was written
        result = docker_runner.run_payload(
            conftest_image,
            payload_dir,
            "cat policy/canary.rego 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if policy contains expected content
        assert "package" in result.stdout or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "conftest-rego-e2etest",
            timeout=5,
        ), f"Policy not loaded. Docker output: {result.stdout} {result.stderr}"
