"""
End-to-end tests for Vitest testing framework payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def vitest_image(docker_runner):
    """Build the npm Docker image for Vitest tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestVitestConfig:
    """Test Vitest config payload."""

    @requires_docker
    def test_vitest_config_triggers_callback(
        self,
        vitest_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Loading vitest.config.js should trigger callback."""
        gen_class = GeneratorRegistry.get("vitest-config")
        assert gen_class is not None, "vitest-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        (payload_dir / "package.json").write_text('{"name": "test", "type": "module"}')

        # Load the vitest config
        result = docker_runner.run_payload(
            vitest_image,
            payload_dir,
            "node vitest.config.js 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "vitest-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
