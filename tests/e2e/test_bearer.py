"""
End-to-end tests for Bearer security scanner payload execution.

These tests verify that Bearer payloads successfully execute and trigger callbacks
when processed by Bearer in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def bearer_image(docker_runner):
    """Build the Bearer Docker image for tests."""
    return docker_runner.build_image("bearer.Dockerfile")


class TestBearerCombined:
    """Test Bearer combined payload (auto-loads .bearer.yml)."""

    @requires_docker
    def test_bearer_combined_ssrf(
        self,
        bearer_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Bearer with default config triggers SSRF via external references."""
        gen_class = GeneratorRegistry.get("bearer-combined")
        assert gen_class is not None, "bearer-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run bearer scan - it will auto-load .bearer.yml
        result = docker_runner.run_payload(
            bearer_image,
            payload_dir,
            "bearer scan . 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Bearer will attempt to contact the configured external URLs
        assert clear_callbacks.wait_for_callback(
            "bearer-combined-e2etest",
            timeout=10,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"
