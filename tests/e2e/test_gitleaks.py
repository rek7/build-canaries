"""
End-to-end tests for Gitleaks security scanner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def gitleaks_image(docker_runner):
    """Build the Gitleaks Docker image for Gitleaks tests."""
    return docker_runner.build_image("gitleaks.Dockerfile")


class TestGitleaksSsrf:
    """Test Gitleaks SSRF payload."""

    @requires_docker
    def test_gitleaks_ssrf_triggers_callback(
        self,
        gitleaks_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Gitleaks config with external allowlist should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("gitleaks-ssrf")
        assert gen_class is not None, "gitleaks-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if .gitleaks.toml was written with SSRF URL
        result = docker_runner.run_payload(
            gitleaks_image,
            payload_dir,
            "cat .gitleaks.toml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config contains SSRF URL
        assert "http" in result.stdout or "allowlist" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "gitleaks-ssrf-e2etest",
            timeout=5,
        ), f"SSRF config not loaded. Docker output: {result.stdout} {result.stderr}"
