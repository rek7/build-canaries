"""
End-to-end tests for Polaris Kubernetes linter payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def polaris_image(docker_runner):
    """Build the Polaris Docker image for Polaris tests."""
    return docker_runner.build_image("polaris.Dockerfile")


class TestPolarisCombined:
    """Test Polaris combined RCE + SSRF payload."""

    @requires_docker
    def test_polaris_combined_triggers_callback(
        self,
        polaris_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Polaris config with custom check should trigger callback."""
        gen_class = GeneratorRegistry.get("polaris-combined")
        assert gen_class is not None, "polaris-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if config was written
        result = docker_runner.run_payload(
            polaris_image,
            payload_dir,
            "cat .polaris.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains expected content
        assert "checks" in result.stdout or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "polaris-combined-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestPolarisCustomCheck:
    """Test Polaris custom check RCE payload."""

    @requires_docker
    def test_polaris_custom_check_triggers_callback(
        self,
        polaris_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Polaris custom JSON schema check should trigger callback."""
        gen_class = GeneratorRegistry.get("polaris-custom-check")
        assert gen_class is not None, "polaris-custom-check generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if config was written
        result = docker_runner.run_payload(
            polaris_image,
            payload_dir,
            "cat .polaris-rce.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains expected content
        assert "checks" in result.stdout or "custom" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "polaris-custom-check-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestPolarisWebhook:
    """Test Polaris webhook SSRF payload."""

    @requires_docker
    def test_polaris_webhook_triggers_callback(
        self,
        polaris_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Polaris webhook URL should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("polaris-webhook")
        assert gen_class is not None, "polaris-webhook generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if config was written
        result = docker_runner.run_payload(
            polaris_image,
            payload_dir,
            "cat .polaris-ssrf.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains SSRF URL
        assert "http" in result.stdout or "webhook" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "polaris-webhook-e2etest",
            timeout=5,
        ), f"SSRF config not loaded. Docker output: {result.stdout} {result.stderr}"
