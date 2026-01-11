"""
End-to-end tests for Gatsby payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def gatsby_image(docker_runner):
    """Build the npm Docker image for Gatsby tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestGatsbyConfig:
    """Test gatsby-config.js payload."""

    @requires_docker
    def test_gatsby_config_triggers_callback(
        self,
        gatsby_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """gatsby-config.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("gatsby-config")
        assert gen_class is not None, "gatsby-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load gatsby-config.js
        result = docker_runner.run_payload(
            gatsby_image,
            payload_dir,
            "node -e \"require('./gatsby-config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "gatsby-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestGatsbyNode:
    """Test gatsby-node.js payload."""

    @requires_docker
    def test_gatsby_node_triggers_callback(
        self,
        gatsby_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """gatsby-node.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("gatsby-node")
        assert gen_class is not None, "gatsby-node generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load gatsby-node.js
        result = docker_runner.run_payload(
            gatsby_image,
            payload_dir,
            "node -e \"require('./gatsby-node.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "gatsby-node-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
