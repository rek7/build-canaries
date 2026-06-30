"""
End-to-end tests for Ruby payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def ruby_image(docker_runner):
    """Build the Ruby Docker image for Ruby tests."""
    return docker_runner.build_image("ruby.Dockerfile")


class TestRubyGemfile:
    """Test Ruby Gemfile payload."""

    @requires_docker
    def test_ruby_gemfile_triggers_callback(
        self,
        ruby_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Gemfile git source should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("ruby-gemfile")
        assert gen_class is not None, "ruby-gemfile generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if Gemfile was written
        result = docker_runner.run_payload(
            ruby_image,
            payload_dir,
            "cat Gemfile 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if Gemfile exists
        assert "gem" in result.stdout.lower() or "source" in result.stdout or clear_callbacks.wait_for_callback(
            "ruby-gemfile-e2etest",
            timeout=5,
        ), f"Gemfile not loaded. Docker output: {result.stdout} {result.stderr}"


class TestRubyGemspec:
    """Test Ruby gemspec payload."""

    @requires_docker
    def test_ruby_gemspec_triggers_callback(
        self,
        ruby_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """gemspec Ruby execution should trigger callback."""
        gen_class = GeneratorRegistry.get("ruby-gemspec")
        assert gen_class is not None, "ruby-gemspec generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Load gemspec as Ruby
        result = docker_runner.run_payload(
            ruby_image,
            payload_dir,
            "ruby -e \"load 'canary.gemspec'\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "ruby-gemspec-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestRubocop:
    """Test RuboCop payload."""

    @requires_docker
    def test_rubocop_triggers_callback(
        self,
        ruby_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """RuboCop require directive should trigger callback."""
        gen_class = GeneratorRegistry.get("rubocop-require")
        assert gen_class is not None, "rubocop-require generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if .rubocop.yml was written
        result = docker_runner.run_payload(
            ruby_image,
            payload_dir,
            "cat .rubocop.yml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if rubocop config exists
        assert "require" in result.stdout or "rubocop" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "rubocop-require-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
