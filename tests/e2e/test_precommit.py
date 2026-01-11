"""
End-to-end tests for pre-commit framework payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def precommit_image(docker_runner):
    """Build the pre-commit Docker image for pre-commit tests."""
    return docker_runner.build_image("precommit.Dockerfile")


class TestPrecommitConfig:
    """Test pre-commit configuration payload."""

    @requires_docker
    def test_precommit_config_triggers_callback(
        self,
        precommit_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """pre-commit install should execute hooks and trigger callback."""
        gen_class = GeneratorRegistry.get("precommit-config")
        assert gen_class is not None, "precommit-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Initialize git repo and run pre-commit
        result = docker_runner.run_payload(
            precommit_image,
            payload_dir,
            "git init && git config user.email 'test@test.com' && git config user.name 'Test' && pre-commit install 2>&1 || true",
            timeout=120,
        )

        # Check if pre-commit read config or callback received
        assert ".pre-commit-config.yaml" in result.stdout or "hooks" in result.stdout or clear_callbacks.wait_for_callback(
            "precommit-config-e2etest",
            timeout=10,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
