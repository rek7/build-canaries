"""
End-to-end tests for Next.js payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def nextjs_image(docker_runner):
    """Build the npm Docker image for Next.js tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestNextjsConfig:
    """Test next.config.js payload."""

    @requires_docker
    def test_nextjs_config_triggers_callback(
        self,
        nextjs_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """next.config.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("nextjs-config")
        assert gen_class is not None, "nextjs-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load next.config.js
        result = docker_runner.run_payload(
            nextjs_image,
            payload_dir,
            "node -e \"require('./next.config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "nextjs-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
