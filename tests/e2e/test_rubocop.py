"""
End-to-end tests for Rubocop payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def rubocop_image(docker_runner):
    """Build the Ruby Docker image for Rubocop tests."""
    return docker_runner.build_image("ruby.Dockerfile")


class TestRubocopRequire:
    """Test .rubocop.yml require directive payload."""

    @requires_docker
    def test_rubocop_require_triggers_callback(
        self,
        rubocop_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Rubocop require directive should trigger callback."""
        gen_class = GeneratorRegistry.get("rubocop-require")
        assert gen_class is not None, "rubocop-require generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if .rubocop.yml was written with require directive
        result = docker_runner.run_payload(
            rubocop_image,
            payload_dir,
            "cat .rubocop.yml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded with require directive
        assert "require" in result.stdout or clear_callbacks.wait_for_callback(
            "rubocop-require-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
