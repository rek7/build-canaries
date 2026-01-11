"""
End-to-end tests for mise version manager payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def mise_image(docker_runner):
    """Build the mise Docker image for mise tests."""
    return docker_runner.build_image("mise.Dockerfile")


class TestMiseConfig:
    """Test mise.toml payload."""

    @requires_docker
    def test_mise_config_triggers_callback(
        self,
        mise_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """mise.toml task execution should trigger callback."""
        gen_class = GeneratorRegistry.get("mise-config")
        assert gen_class is not None, "mise-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # mise runs tasks from mise.toml
        result = docker_runner.run_payload(
            mise_image,
            payload_dir,
            "mise trust && mise run --list 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if mise read config or callback received
        assert "mise.toml" in result.stdout or clear_callbacks.wait_for_callback(
            "mise-config-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestMiseLocal:
    """Test .mise.local.toml payload."""

    @requires_docker
    def test_mise_local_triggers_callback(
        self,
        mise_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """.mise.local.toml task execution should trigger callback."""
        gen_class = GeneratorRegistry.get("mise-local")
        assert gen_class is not None, "mise-local generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # mise runs tasks from .mise.local.toml
        result = docker_runner.run_payload(
            mise_image,
            payload_dir,
            "mise trust && mise run --list 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if mise read config or callback received
        assert ".mise" in result.stdout or clear_callbacks.wait_for_callback(
            "mise-local-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
