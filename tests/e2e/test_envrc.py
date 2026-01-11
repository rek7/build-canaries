"""
End-to-end tests for direnv/envrc payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def direnv_image(docker_runner):
    """Build the direnv Docker image for tests."""
    return docker_runner.build_image("direnv.Dockerfile")


class TestEnvrcDirenv:
    """Test .envrc payload."""

    @requires_docker
    def test_envrc_triggers_callback(
        self,
        direnv_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """direnv allow should execute .envrc and trigger callback."""
        gen_class = GeneratorRegistry.get("envrc-direnv")
        assert gen_class is not None, "envrc-direnv generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Allow and load the envrc
        result = docker_runner.run_payload(
            direnv_image,
            payload_dir,
            "direnv allow . && eval \"$(direnv export bash)\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "envrc-direnv-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
