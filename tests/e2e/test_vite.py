"""
End-to-end tests for Vite bundler payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def vite_image(docker_runner):
    """Build the npm Docker image for Vite tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestViteConfig:
    """Test Vite config payload."""

    @requires_docker
    def test_vite_config_triggers_callback(
        self,
        vite_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Loading vite.config.js should trigger callback."""
        gen_class = GeneratorRegistry.get("vite-config")
        assert gen_class is not None, "vite-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test", "type": "module"}')

        # Load the vite config
        result = docker_runner.run_payload(
            vite_image,
            payload_dir,
            "node vite.config.js 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "vite-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
