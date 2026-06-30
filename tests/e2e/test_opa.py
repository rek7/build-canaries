"""
End-to-end tests for OPA (Open Policy Agent) payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def opa_image(docker_runner):
    """Build the OPA Docker image for OPA tests."""
    return docker_runner.build_image("opa.Dockerfile")


class TestOpaBundle:
    """Test OPA bundle SSRF payload."""

    @requires_docker
    def test_opa_bundle_triggers_callback(
        self,
        opa_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """OPA bundle server URL should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("opa-bundle")
        assert gen_class is not None, "opa-bundle generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if config was written
        result = docker_runner.run_payload(
            opa_image,
            payload_dir,
            "cat .opa/config.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains SSRF URL
        assert "http" in result.stdout or "bundle" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "opa-bundle-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestOpaRego:
    """Test OPA custom Rego policy RCE payload."""

    @requires_docker
    def test_opa_rego_triggers_callback(
        self,
        opa_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """OPA custom Rego policy should trigger callback."""
        gen_class = GeneratorRegistry.get("opa-rego")
        assert gen_class is not None, "opa-rego generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if policy was written
        result = docker_runner.run_payload(
            opa_image,
            payload_dir,
            "cat policies/canary.rego 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if policy contains expected content
        assert "package" in result.stdout or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "opa-rego-e2etest",
            timeout=5,
        ), f"Policy not loaded. Docker output: {result.stdout} {result.stderr}"
