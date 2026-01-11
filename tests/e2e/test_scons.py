"""
End-to-end tests for SCons build system payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def scons_image(docker_runner):
    """Build the pip Docker image for SCons tests (SCons is Python-based)."""
    return docker_runner.build_image("pip.Dockerfile")


class TestSConsConstruct:
    """Test SCons SConstruct payload."""

    @requires_docker
    def test_sconstruct_triggers_callback(
        self,
        scons_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Running scons should execute SConstruct and trigger callback."""
        gen_class = GeneratorRegistry.get("scons-construct")
        assert gen_class is not None, "scons-construct generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Install scons and run it
        result = docker_runner.run_payload(
            scons_image,
            payload_dir,
            "pip install scons && scons 2>&1 || true",
            timeout=120,
        )

        assert clear_callbacks.wait_for_callback(
            "scons-construct-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
