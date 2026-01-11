"""
End-to-end tests for Rake payload execution.

These tests verify that Rake payloads successfully execute and trigger callbacks
when processed by Rake in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def rake_image(docker_runner):
    """Build the Rake Docker image for tests."""
    return docker_runner.build_image("ruby.Dockerfile")


class TestRakeDefault:
    """Test Rake default task RCE payload."""

    @requires_docker
    def test_rake_triggers_callback(
        self,
        rake_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """rake should execute default task and trigger callback."""
        gen_class = GeneratorRegistry.get("rake-default")
        assert gen_class is not None, "rake-default generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run rake in Docker
        result = docker_runner.run_payload(
            rake_image,
            payload_dir,
            "rake 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "rake-default-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestRubyGemspec:
    """Test Ruby gemspec RCE payload."""

    @requires_docker
    def test_gemspec_triggers_callback(
        self,
        rake_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """gem build should execute gemspec and trigger callback."""
        gen_class = GeneratorRegistry.get("ruby-gemspec")
        assert gen_class is not None, "ruby-gemspec generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run gem build in Docker
        result = docker_runner.run_payload(
            rake_image,
            payload_dir,
            "gem build *.gemspec 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "ruby-gemspec-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
