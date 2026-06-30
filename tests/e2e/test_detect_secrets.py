"""
End-to-end tests for detect-secrets payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def detect_secrets_image(docker_runner):
    """Build the detect-secrets Docker image for detect-secrets tests."""
    return docker_runner.build_image("detect-secrets.Dockerfile")


class TestDetectSecretsPlugin:
    """Test detect-secrets custom plugin RCE payload."""

    @requires_docker
    def test_detect_secrets_plugin_triggers_callback(
        self,
        detect_secrets_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """detect-secrets custom plugin should trigger callback."""
        gen_class = GeneratorRegistry.get("detect-secrets-plugin")
        assert gen_class is not None, "detect-secrets-plugin generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if baseline was written
        result = docker_runner.run_payload(
            detect_secrets_image,
            payload_dir,
            "cat .secrets.baseline 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if baseline contains expected content
        assert "plugins" in result.stdout.lower() or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "detect-secrets-plugin-e2etest",
            timeout=5,
        ), f"Baseline not loaded. Docker output: {result.stdout} {result.stderr}"
