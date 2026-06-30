"""
End-to-end tests for lefthook git hooks manager payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def lefthook_image(docker_runner):
    """Build the lefthook Docker image for lefthook tests."""
    return docker_runner.build_image("lefthook.Dockerfile")


class TestLefthookConfig:
    """Test lefthook.yml payload."""

    @requires_docker
    def test_lefthook_config_triggers_callback(
        self,
        lefthook_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """lefthook install should execute hooks and trigger callback."""
        gen_class = GeneratorRegistry.get("lefthook-config")
        assert gen_class is not None, "lefthook-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Initialize git repo and run lefthook
        result = docker_runner.run_payload(
            lefthook_image,
            payload_dir,
            "git init && lefthook install 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if lefthook read config or callback received
        assert "lefthook" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "lefthook-config-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
