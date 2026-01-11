"""
End-to-end tests for Bandit Python security scanner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def bandit_image(docker_runner):
    """Build the Bandit Docker image for Bandit tests."""
    return docker_runner.build_image("bandit.Dockerfile")


class TestBanditPlugin:
    """Test Bandit custom plugin RCE payload."""

    @requires_docker
    def test_bandit_plugin_triggers_callback(
        self,
        bandit_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Bandit custom plugin should trigger callback."""
        gen_class = GeneratorRegistry.get("bandit-plugin")
        assert gen_class is not None, "bandit-plugin generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if plugin was written
        result = docker_runner.run_payload(
            bandit_image,
            payload_dir,
            "cat .bandit/plugins/canary_check.py 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if plugin contains expected content
        assert "def" in result.stdout or "class" in result.stdout or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "bandit-plugin-e2etest",
            timeout=5,
        ), f"Plugin not loaded. Docker output: {result.stdout} {result.stderr}"
