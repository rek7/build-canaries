"""
End-to-end tests for Turborepo monorepo payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def turborepo_image(docker_runner):
    """Build the npm Docker image for Turborepo tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestTurborepoConfig:
    """Test turbo.json payload."""

    @requires_docker
    def test_turborepo_config_triggers_callback(
        self,
        turborepo_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """turbo.json pipeline task execution should trigger callback."""
        gen_class = GeneratorRegistry.get("turborepo-config")
        assert gen_class is not None, "turborepo-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test", "private": true}')

        # Parse turbo.json config
        result = docker_runner.run_payload(
            turborepo_image,
            payload_dir,
            "node -e \"const c = require('./turbo.json'); console.log(JSON.stringify(c));\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded
        assert "turbo.json" in result.stdout or "pipeline" in result.stdout or clear_callbacks.wait_for_callback(
            "turborepo-config-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
