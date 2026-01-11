"""
End-to-end tests for SvelteKit payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def sveltekit_image(docker_runner):
    """Build the npm Docker image for SvelteKit tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestSveltekitConfig:
    """Test svelte.config.js payload."""

    @requires_docker
    def test_sveltekit_config_triggers_callback(
        self,
        sveltekit_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """svelte.config.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("sveltekit-config")
        assert gen_class is not None, "sveltekit-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load svelte.config.js
        result = docker_runner.run_payload(
            sveltekit_image,
            payload_dir,
            "node -e \"require('./svelte.config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "sveltekit-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
