"""
End-to-end tests for Safety Python dependency checker payload execution.

These tests verify that Safety payloads successfully execute and trigger callbacks
when processed by Safety in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def safety_image(docker_runner):
    """Build the Safety Docker image for tests."""
    return docker_runner.build_image("safety.Dockerfile")


class TestSafetySSRF:
    """Test Safety SSRF payload (auto-loads .safety-policy.yml)."""

    @requires_docker
    def test_safety_custom_database(
        self,
        safety_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Safety check with custom database URL triggers SSRF."""
        gen_class = GeneratorRegistry.get("safety-ssrf")
        assert gen_class is not None, "safety-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a minimal requirements.txt for Safety to check
        (payload_dir / "requirements.txt").write_text("requests==2.31.0\nflask==3.0.0\n")

        # Run safety check - it auto-loads .safety-policy.yml
        result = docker_runner.run_payload(
            safety_image,
            payload_dir,
            "safety check -r requirements.txt 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Safety will attempt to use the configured database URL
        assert clear_callbacks.wait_for_callback(
            "safety-ssrf-e2etest",
            timeout=10,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"
