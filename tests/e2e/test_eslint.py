"""
End-to-end tests for ESLint payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def eslint_image(docker_runner):
    """Build the npm Docker image for ESLint tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestEslintConfig:
    """Test ESLint config payload."""

    @requires_docker
    def test_eslint_config_triggers_callback(
        self,
        eslint_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Loading .eslintrc.js should trigger callback."""
        gen_class = GeneratorRegistry.get("eslint-config")
        assert gen_class is not None, "eslint-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load the eslint config
        result = docker_runner.run_payload(
            eslint_image,
            payload_dir,
            "node -e \"require('./.eslintrc.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "eslint-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
