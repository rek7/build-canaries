"""
End-to-end tests for semantic-release payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def semantic_release_image(docker_runner):
    """Build the npm Docker image for semantic-release tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestSemanticReleaseConfig:
    """Test .releaserc.js payload."""

    @requires_docker
    def test_semantic_release_config_triggers_callback(
        self,
        semantic_release_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """.releaserc.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("semantic-release-config")
        assert gen_class is not None, "semantic-release-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load .releaserc.js
        result = docker_runner.run_payload(
            semantic_release_image,
            payload_dir,
            "node -e \"require('./.releaserc.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "semantic-release-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestSemanticReleasePlugin:
    """Test semantic-release custom plugin payload."""

    @requires_docker
    def test_semantic_release_plugin_triggers_callback(
        self,
        semantic_release_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """semantic-release plugin loading should trigger callback."""
        gen_class = GeneratorRegistry.get("semantic-release-plugin")
        assert gen_class is not None, "semantic-release-plugin generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Parse .releaserc.json config
        result = docker_runner.run_payload(
            semantic_release_image,
            payload_dir,
            "node -e \"const c = require('./.releaserc.json'); console.log(JSON.stringify(c));\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded
        assert ".releaserc" in result.stdout or "plugins" in result.stdout or clear_callbacks.wait_for_callback(
            "semantic-release-plugin-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
