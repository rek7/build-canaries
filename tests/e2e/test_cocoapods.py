"""
End-to-end tests for CocoaPods payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def cocoapods_image(docker_runner):
    """Build the Ruby Docker image for CocoaPods tests."""
    return docker_runner.build_image("ruby.Dockerfile")


class TestCocoapodsPodfile:
    """Test CocoaPods Podfile payload."""

    @requires_docker
    def test_cocoapods_podfile_triggers_callback(
        self,
        cocoapods_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Podfile Ruby execution should trigger callback."""
        gen_class = GeneratorRegistry.get("cocoapods-podfile")
        assert gen_class is not None, "cocoapods-podfile generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Load Podfile as Ruby
        result = docker_runner.run_payload(
            cocoapods_image,
            payload_dir,
            "ruby -e \"load 'Podfile'\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "cocoapods-podfile-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
