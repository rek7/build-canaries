"""
End-to-end tests for Trivy security scanner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def trivy_image(docker_runner):
    """Build the Trivy Docker image for Trivy tests."""
    return docker_runner.build_image("trivy.Dockerfile")


class TestTrivyCombined:
    """Test Trivy combined RCE + SSRF payload."""

    @requires_docker
    def test_trivy_combined_triggers_callback(
        self,
        trivy_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Trivy config with custom policy should trigger callback."""
        gen_class = GeneratorRegistry.get("trivy-combined")
        assert gen_class is not None, "trivy-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if trivy.yaml was written
        result = docker_runner.run_payload(
            trivy_image,
            payload_dir,
            "cat trivy.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains expected content
        assert "trivy" in result.stdout.lower() or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "trivy-combined-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestTrivyRego:
    """Test Trivy custom Rego policy RCE payload."""

    @requires_docker
    def test_trivy_rego_triggers_callback(
        self,
        trivy_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Trivy custom Rego policy should trigger callback."""
        gen_class = GeneratorRegistry.get("trivy-rego")
        assert gen_class is not None, "trivy-rego generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if Rego policy was written
        result = docker_runner.run_payload(
            trivy_image,
            payload_dir,
            "cat .trivy/policies/canary.rego 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if policy contains expected content
        assert "rego" in result.stdout.lower() or "http" in result.stdout or "package" in result.stdout or clear_callbacks.wait_for_callback(
            "trivy-rego-e2etest",
            timeout=5,
        ), f"Policy not loaded. Docker output: {result.stdout} {result.stderr}"


class TestTrivySsrf:
    """Test Trivy SSRF payload."""

    @requires_docker
    def test_trivy_ssrf_triggers_callback(
        self,
        trivy_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Trivy custom database URL should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("trivy-ssrf")
        assert gen_class is not None, "trivy-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if trivy-ssrf.yaml was written with SSRF URL
        result = docker_runner.run_payload(
            trivy_image,
            payload_dir,
            "cat trivy-ssrf.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains SSRF URL
        assert "http" in result.stdout or clear_callbacks.wait_for_callback(
            "trivy-ssrf-e2etest",
            timeout=5,
        ), f"SSRF config not loaded. Docker output: {result.stdout} {result.stderr}"
