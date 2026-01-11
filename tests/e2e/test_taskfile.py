"""
End-to-end tests for Taskfile payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def taskfile_image(docker_runner):
    """Build the Taskfile Docker image for tests."""
    return docker_runner.build_image("taskfile.Dockerfile")


class TestTaskfile:
    """Test Taskfile payload."""

    @requires_docker
    def test_taskfile_triggers_callback(
        self,
        taskfile_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Running task should execute Taskfile.yml and trigger callback."""
        gen_class = GeneratorRegistry.get("taskfile-taskfile")
        assert gen_class is not None, "taskfile-taskfile generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run task
        result = docker_runner.run_payload(
            taskfile_image,
            payload_dir,
            "task 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "taskfile-taskfile-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
