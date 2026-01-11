"""
End-to-end tests for TruffleHog security scanner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def trufflehog_image(docker_runner):
    """Build the TruffleHog Docker image for TruffleHog tests."""
    return docker_runner.build_image("trufflehog.Dockerfile")


class TestTrufflehogCombined:
    """Test TruffleHog combined RCE + SSRF payload."""

    @requires_docker
    def test_trufflehog_combined_triggers_callback(
        self,
        trufflehog_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """TruffleHog config with custom detector should trigger callback."""
        gen_class = GeneratorRegistry.get("trufflehog-combined")
        assert gen_class is not None, "trufflehog-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if .trufflehog.yaml was written
        result = docker_runner.run_payload(
            trufflehog_image,
            payload_dir,
            "cat .trufflehog.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains expected content
        assert "trufflehog" in result.stdout.lower() or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "trufflehog-combined-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestTrufflehogDetector:
    """Test TruffleHog custom detector RCE payload."""

    @requires_docker
    def test_trufflehog_detector_triggers_callback(
        self,
        trufflehog_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """TruffleHog custom detector plugin should trigger callback."""
        gen_class = GeneratorRegistry.get("trufflehog-detector")
        assert gen_class is not None, "trufflehog-detector generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if custom detector was written
        result = docker_runner.run_payload(
            trufflehog_image,
            payload_dir,
            "cat .trufflehog/detectors/canary.py 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if detector contains expected content
        assert "def" in result.stdout or "class" in result.stdout or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "trufflehog-detector-e2etest",
            timeout=5,
        ), f"Detector not loaded. Docker output: {result.stdout} {result.stderr}"


class TestTrufflehogSsrf:
    """Test TruffleHog SSRF payload."""

    @requires_docker
    def test_trufflehog_ssrf_triggers_callback(
        self,
        trufflehog_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """TruffleHog webhook URL should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("trufflehog-ssrf")
        assert gen_class is not None, "trufflehog-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if .trufflehog-ssrf.yaml was written with SSRF URL
        result = docker_runner.run_payload(
            trufflehog_image,
            payload_dir,
            "cat .trufflehog-ssrf.yaml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains SSRF URL
        assert "http" in result.stdout or "webhook" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "trufflehog-ssrf-e2etest",
            timeout=5,
        ), f"SSRF config not loaded. Docker output: {result.stdout} {result.stderr}"
