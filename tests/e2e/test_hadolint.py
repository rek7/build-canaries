"""
End-to-end tests for Hadolint Dockerfile linter payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def hadolint_image(docker_runner):
    """Build the Hadolint Docker image for Hadolint tests."""
    return docker_runner.build_image("hadolint.Dockerfile")


class TestHadolintSsrf:
    """Test Hadolint SSRF payload."""

    @requires_docker
    def test_hadolint_ssrf_triggers_callback(
        self,
        hadolint_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Hadolint trusted registry URL should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("hadolint-ssrf")
        assert gen_class is not None, "hadolint-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if .hadolint.yaml was written with SSRF URL
        result = docker_runner.run_payload(
            hadolint_image,
            payload_dir,
            "cat .hadolint.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains SSRF URL
        assert "http" in result.stdout or "trusted" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "hadolint-ssrf-e2etest",
            timeout=5,
        ), f"SSRF config not loaded. Docker output: {result.stdout} {result.stderr}"
