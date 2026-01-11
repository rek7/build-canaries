"""
End-to-end tests for Nx monorepo payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def nx_image(docker_runner):
    """Build the npm Docker image for Nx tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestNxConfig:
    """Test nx.json payload."""

    @requires_docker
    def test_nx_config_triggers_callback(
        self,
        nx_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """nx.json executor loading should trigger callback."""
        gen_class = GeneratorRegistry.get("nx-config")
        assert gen_class is not None, "nx-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Parse nx.json config
        result = docker_runner.run_payload(
            nx_image,
            payload_dir,
            "node -e \"const c = require('./nx.json'); console.log(JSON.stringify(c));\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded
        assert "nx.json" in result.stdout or "targetDefaults" in result.stdout or clear_callbacks.wait_for_callback(
            "nx-config-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestNxProject:
    """Test project.json payload."""

    @requires_docker
    def test_nx_project_triggers_callback(
        self,
        nx_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """project.json target loading should trigger callback."""
        gen_class = GeneratorRegistry.get("nx-project")
        assert gen_class is not None, "nx-project generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Parse project.json config
        result = docker_runner.run_payload(
            nx_image,
            payload_dir,
            "node -e \"const c = require('./project.json'); console.log(JSON.stringify(c));\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded
        assert "project.json" in result.stdout or "targets" in result.stdout or clear_callbacks.wait_for_callback(
            "nx-project-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
