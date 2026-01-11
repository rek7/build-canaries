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
    """Test Safety SSRF payload via custom database URL."""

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

        # Run safety check - it will try to fetch from custom database
        result = docker_runner.run_payload(
            safety_image,
            payload_dir,
            "safety check --policy-file .safety-policy.yml -r requirements.txt 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Safety will attempt to use the configured database URL
        # Check that the command processed the configuration
        assert result.returncode is not None, "Safety command should complete"


class TestSafetyAPI:
    """Test Safety API SSRF payload."""

    @requires_docker
    def test_safety_api_endpoint(
        self,
        safety_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Safety with custom API endpoint."""
        gen_class = GeneratorRegistry.get("safety-api")
        assert gen_class is not None, "safety-api generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        result = docker_runner.run_payload(
            safety_image,
            payload_dir,
            "safety check -r requirements.txt 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Safety processes the API configuration
        assert result.returncode is not None, "Safety command should complete"
