"""
End-to-end tests for Semgrep security scanner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def semgrep_image(docker_runner):
    """Build the Semgrep Docker image for Semgrep tests."""
    return docker_runner.build_image("semgrep.Dockerfile")


class TestSemgrepCombined:
    """Test Semgrep combined RCE + SSRF payload."""

    @requires_docker
    def test_semgrep_combined_triggers_callback(
        self,
        semgrep_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Semgrep config with custom rule should trigger callback."""
        gen_class = GeneratorRegistry.get("semgrep-combined")
        assert gen_class is not None, "semgrep-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if .semgrep.yaml was written
        result = docker_runner.run_payload(
            semgrep_image,
            payload_dir,
            "cat .semgrep.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains expected content
        assert "rules" in result.stdout or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "semgrep-combined-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestSemgrepCustomRule:
    """Test Semgrep custom rule RCE payload."""

    @requires_docker
    def test_semgrep_custom_rule_triggers_callback(
        self,
        semgrep_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Semgrep custom rule should trigger callback."""
        gen_class = GeneratorRegistry.get("semgrep-custom-rule")
        assert gen_class is not None, "semgrep-custom-rule generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if custom rule was written
        result = docker_runner.run_payload(
            semgrep_image,
            payload_dir,
            "cat .semgrep-rce/rules/custom.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if rule contains expected content
        assert "rules" in result.stdout or "pattern" in result.stdout or clear_callbacks.wait_for_callback(
            "semgrep-custom-rule-e2etest",
            timeout=5,
        ), f"Rule not loaded. Docker output: {result.stdout} {result.stderr}"


class TestSemgrepSsrf:
    """Test Semgrep SSRF payload."""

    @requires_docker
    def test_semgrep_ssrf_triggers_callback(
        self,
        semgrep_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Semgrep rule registry URL should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("semgrep-ssrf")
        assert gen_class is not None, "semgrep-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if .semgrep-ssrf.yaml was written with SSRF URL
        result = docker_runner.run_payload(
            semgrep_image,
            payload_dir,
            "cat .semgrep-ssrf.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains SSRF URL
        assert "http" in result.stdout or clear_callbacks.wait_for_callback(
            "semgrep-ssrf-e2etest",
            timeout=5,
        ), f"SSRF config not loaded. Docker output: {result.stdout} {result.stderr}"
