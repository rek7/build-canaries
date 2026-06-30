"""
End-to-end tests for Apache Ant payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def ant_image(docker_runner):
    """Build the Ant Docker image for tests."""
    return docker_runner.build_image("ant.Dockerfile")


class TestAntExec:
    """Test Ant exec task payload."""

    @requires_docker
    def test_ant_exec_triggers_callback(
        self,
        ant_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """ant should execute exec task and trigger callback."""
        gen_class = GeneratorRegistry.get("ant-exec")
        assert gen_class is not None, "ant-exec generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run ant
        result = docker_runner.run_payload(
            ant_image,
            payload_dir,
            "ant 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "ant-exec-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestAntScript:
    """Test Ant script task payload."""

    @requires_docker
    def test_ant_script_triggers_callback(
        self,
        ant_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """ant should execute script task and trigger callback."""
        gen_class = GeneratorRegistry.get("ant-script")
        assert gen_class is not None, "ant-script generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run ant
        result = docker_runner.run_payload(
            ant_image,
            payload_dir,
            "ant 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "ant-script-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
