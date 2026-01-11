"""
End-to-end tests for Astro payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def astro_image(docker_runner):
    """Build the npm Docker image for Astro tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestAstroConfig:
    """Test astro.config.mjs payload."""

    @requires_docker
    def test_astro_config_triggers_callback(
        self,
        astro_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """astro.config.mjs execution should trigger callback."""
        gen_class = GeneratorRegistry.get("astro-config")
        assert gen_class is not None, "astro-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json with module type
        (payload_dir / "package.json").write_text('{"name": "test", "type": "module"}')

        # Load astro.config.mjs
        result = docker_runner.run_payload(
            astro_image,
            payload_dir,
            "node astro.config.mjs 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "astro-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
