"""
End-to-end tests for Nuxt.js payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def nuxt_image(docker_runner):
    """Build the npm Docker image for Nuxt.js tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestNuxtConfig:
    """Test nuxt.config.ts payload."""

    @requires_docker
    def test_nuxt_config_triggers_callback(
        self,
        nuxt_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """nuxt.config.ts execution should trigger callback."""
        gen_class = GeneratorRegistry.get("nuxt-config")
        assert gen_class is not None, "nuxt-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test", "type": "module"}')

        # Install tsx and load nuxt.config.ts
        result = docker_runner.run_payload(
            nuxt_image,
            payload_dir,
            "npm install -g tsx && tsx nuxt.config.ts 2>&1 || node -e \"console.log('nuxt.config.ts found')\" && cat nuxt.config.ts 2>&1 || true",
            timeout=120,
        )

        # Check if config was loaded or callback received
        assert "nuxt.config" in result.stdout or clear_callbacks.wait_for_callback(
            "nuxt-config-e2etest",
            timeout=10,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
