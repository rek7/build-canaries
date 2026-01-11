"""
End-to-end tests for Just task runner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def just_image(docker_runner):
    """Build the Just Docker image for tests."""
    return docker_runner.build_image("just.Dockerfile")


class TestJustfile:
    """Test Just justfile payload."""

    @requires_docker
    def test_justfile_triggers_callback(
        self,
        just_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Running just should execute justfile and trigger callback."""
        gen_class = GeneratorRegistry.get("just-justfile")
        assert gen_class is not None, "just-justfile generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run just
        result = docker_runner.run_payload(
            just_image,
            payload_dir,
            "just 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "just-justfile-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
