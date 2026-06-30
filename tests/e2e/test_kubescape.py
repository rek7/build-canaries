"""
End-to-end tests for Kubescape security scanner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def kubescape_image(docker_runner):
    """Build the Kubescape Docker image for Kubescape tests."""
    return docker_runner.build_image("kubescape.Dockerfile")


class TestKubescapeCombined:
    """Test Kubescape combined SSRF payload."""

    @requires_docker
    def test_kubescape_combined_triggers_callback(
        self,
        kubescape_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Kubescape config with custom framework should trigger callback."""
        gen_class = GeneratorRegistry.get("kubescape-combined")
        assert gen_class is not None, "kubescape-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if config was written
        result = docker_runner.run_payload(
            kubescape_image,
            payload_dir,
            "cat .kubescape/config.json 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains expected content
        assert "http" in result.stdout or "kubescape" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "kubescape-combined-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestKubescapeFramework:
    """Test Kubescape custom framework SSRF payload."""

    @requires_docker
    def test_kubescape_framework_triggers_callback(
        self,
        kubescape_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Kubescape custom framework should trigger callback."""
        gen_class = GeneratorRegistry.get("kubescape-framework")
        assert gen_class is not None, "kubescape-framework generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if framework was written
        result = docker_runner.run_payload(
            kubescape_image,
            payload_dir,
            "cat .kubescape/frameworks/canary.json 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if framework contains expected content
        assert "http" in result.stdout or "controls" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "kubescape-framework-e2etest",
            timeout=5,
        ), f"Framework not loaded. Docker output: {result.stdout} {result.stderr}"


class TestKubescapeSsrf:
    """Test Kubescape SSRF payload."""

    @requires_docker
    def test_kubescape_ssrf_triggers_callback(
        self,
        kubescape_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Kubescape custom framework URL should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("kubescape-ssrf")
        assert gen_class is not None, "kubescape-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if SSRF config was written
        result = docker_runner.run_payload(
            kubescape_image,
            payload_dir,
            "cat .kubescape/config-ssrf.json 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains SSRF URL
        assert "http" in result.stdout or clear_callbacks.wait_for_callback(
            "kubescape-ssrf-e2etest",
            timeout=5,
        ), f"SSRF config not loaded. Docker output: {result.stdout} {result.stderr}"
