"""
End-to-end tests for Webpack bundler payload execution.

These tests verify that Webpack payloads successfully execute and trigger callbacks
when processed in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def webpack_image(docker_runner):
    """Build the npm Docker image for Webpack tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestWebpackConfig:
    """Test Webpack config payload."""

    @requires_docker
    def test_webpack_config_triggers_callback(
        self,
        webpack_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Loading webpack.config.js should trigger callback."""
        gen_class = GeneratorRegistry.get("webpack-config")
        assert gen_class is not None, "webpack-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        package_json = """{
    "name": "canary-test",
    "version": "1.0.0"
}
"""
        (payload_dir / "package.json").write_text(package_json)

        # Load the webpack config (executes on require)
        result = docker_runner.run_payload(
            webpack_image,
            payload_dir,
            "node -e \"require('./webpack.config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "webpack-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
