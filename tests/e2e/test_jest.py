"""
End-to-end tests for Jest testing framework payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def jest_image(docker_runner):
    """Build the npm Docker image for Jest tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestJestConfig:
    """Test Jest config payload."""

    @requires_docker
    def test_jest_config_triggers_callback(
        self,
        jest_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Loading jest.config.js should trigger callback."""
        gen_class = GeneratorRegistry.get("jest-config")
        assert gen_class is not None, "jest-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load the jest config
        result = docker_runner.run_payload(
            jest_image,
            payload_dir,
            "node -e \"require('./jest.config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "jest-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestJestSetup:
    """Test Jest setup file payload."""

    @requires_docker
    def test_jest_setup_triggers_callback(
        self,
        jest_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Loading jest setup file should trigger callback."""
        gen_class = GeneratorRegistry.get("jest-setup")
        assert gen_class is not None, "jest-setup generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load the jest setup file
        result = docker_runner.run_payload(
            jest_image,
            payload_dir,
            "node -e \"require('./jest.setup.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "jest-setup-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
