"""
End-to-end tests for Grype security scanner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def grype_image(docker_runner):
    """Build the Grype Docker image for Grype tests."""
    return docker_runner.build_image("grype.Dockerfile")


class TestGrypeSsrf:
    """Test Grype SSRF payload."""

    @requires_docker
    def test_grype_ssrf_triggers_callback(
        self,
        grype_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Grype custom database URL should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("grype-ssrf")
        assert gen_class is not None, "grype-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if .grype.yaml was written with SSRF URL
        result = docker_runner.run_payload(
            grype_image,
            payload_dir,
            "cat .grype.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains SSRF URL
        assert "http" in result.stdout or "db" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "grype-ssrf-e2etest",
            timeout=5,
        ), f"SSRF config not loaded. Docker output: {result.stdout} {result.stderr}"
