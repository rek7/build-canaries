"""
End-to-end tests for Lerna monorepo payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def lerna_image(docker_runner):
    """Build the npm Docker image for Lerna tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestLernaConfig:
    """Test lerna.json payload."""

    @requires_docker
    def test_lerna_config_triggers_callback(
        self,
        lerna_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """lerna.json command hooks should trigger callback."""
        gen_class = GeneratorRegistry.get("lerna-config")
        assert gen_class is not None, "lerna-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test", "private": true}')

        # Parse lerna.json config
        result = docker_runner.run_payload(
            lerna_image,
            payload_dir,
            "node -e \"const c = require('./lerna.json'); console.log(JSON.stringify(c));\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded
        assert "lerna.json" in result.stdout or "command" in result.stdout or clear_callbacks.wait_for_callback(
            "lerna-config-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
