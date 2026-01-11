"""
End-to-end tests for Prettier payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def prettier_image(docker_runner):
    """Build the npm Docker image for Prettier tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestPrettierConfig:
    """Test Prettier config payload."""

    @requires_docker
    def test_prettier_config_triggers_callback(
        self,
        prettier_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Loading prettier.config.js should trigger callback."""
        gen_class = GeneratorRegistry.get("prettier-config")
        assert gen_class is not None, "prettier-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load the prettier config
        result = docker_runner.run_payload(
            prettier_image,
            payload_dir,
            "node -e \"require('./prettier.config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "prettier-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
