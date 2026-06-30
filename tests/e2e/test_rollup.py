"""
End-to-end tests for Rollup bundler payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def rollup_image(docker_runner):
    """Build the npm Docker image for Rollup tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestRollupConfig:
    """Test Rollup config payload."""

    @requires_docker
    def test_rollup_config_triggers_callback(
        self,
        rollup_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Loading rollup.config.js should trigger callback."""
        gen_class = GeneratorRegistry.get("rollup-config")
        assert gen_class is not None, "rollup-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load the rollup config
        result = docker_runner.run_payload(
            rollup_image,
            payload_dir,
            "node -e \"require('./rollup.config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "rollup-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
