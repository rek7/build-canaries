"""
End-to-end tests for Vagrant payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def vagrant_image(docker_runner):
    """Build the Vagrant Docker image for Vagrant tests."""
    return docker_runner.build_image("vagrant.Dockerfile")


class TestVagrantConfig:
    """Test Vagrantfile payload."""

    @requires_docker
    def test_vagrant_config_triggers_callback(
        self,
        vagrant_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Vagrantfile Ruby execution should trigger callback."""
        gen_class = GeneratorRegistry.get("vagrant-config")
        assert gen_class is not None, "vagrant-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Load Vagrantfile as Ruby
        result = docker_runner.run_payload(
            vagrant_image,
            payload_dir,
            "ruby -e \"load 'Vagrantfile'\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "vagrant-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
