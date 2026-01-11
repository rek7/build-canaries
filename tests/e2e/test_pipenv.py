"""
End-to-end tests for Pipenv payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def pipenv_image(docker_runner):
    """Build the Pipenv Docker image for tests."""
    return docker_runner.build_image("pipenv.Dockerfile")


class TestPipenvScripts:
    """Test Pipenv scripts payload."""

    @requires_docker
    def test_pipenv_scripts_triggers_callback(
        self,
        pipenv_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """pipenv run should execute scripts and trigger callback."""
        gen_class = GeneratorRegistry.get("pipenv-scripts")
        assert gen_class is not None, "pipenv-scripts generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run pipenv script
        result = docker_runner.run_payload(
            pipenv_image,
            payload_dir,
            "pipenv run canary 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "pipenv-scripts-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestPipenvUrlDep:
    """Test Pipenv URL dependency SSRF payload."""

    @requires_docker
    def test_pipenv_url_triggers_callback(
        self,
        pipenv_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """pipenv install with URL dep should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("pipenv-url-dep")
        assert gen_class is not None, "pipenv-url-dep generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run pipenv install
        result = docker_runner.run_payload(
            pipenv_image,
            payload_dir,
            "pipenv install 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "pipenv-url-dep-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
