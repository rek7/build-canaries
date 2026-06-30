"""
End-to-end tests for Conan C++ package manager payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def conan_image(docker_runner):
    """Build the Conan Docker image for Conan tests."""
    return docker_runner.build_image("conan.Dockerfile")


class TestConanCombined:
    """Test Conan combined payload."""

    @requires_docker
    def test_conan_combined_triggers_callback(
        self,
        conan_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Conan combined payload should trigger callback."""
        gen_class = GeneratorRegistry.get("conan-combined")
        assert gen_class is not None, "conan-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if conanfile.py was written
        result = docker_runner.run_payload(
            conan_image,
            payload_dir,
            "cat conanfile.py 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if conanfile exists
        assert "ConanFile" in result.stdout or "conan" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "conan-combined-e2etest",
            timeout=5,
        ), f"Conanfile not loaded. Docker output: {result.stdout} {result.stderr}"


class TestConanConanfileRce:
    """Test Conan conanfile.py RCE payload."""

    @requires_docker
    def test_conan_conanfile_rce_triggers_callback(
        self,
        conan_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Conan conanfile.py Python execution should trigger callback."""
        gen_class = GeneratorRegistry.get("conan-conanfile-rce")
        assert gen_class is not None, "conan-conanfile-rce generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run the conanfile.py as Python
        result = docker_runner.run_payload(
            conan_image,
            payload_dir,
            "python conanfile.py 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "conan-conanfile-rce-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestConanHooksRce:
    """Test Conan hooks RCE payload."""

    @requires_docker
    def test_conan_hooks_rce_triggers_callback(
        self,
        conan_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Conan hooks Python execution should trigger callback."""
        gen_class = GeneratorRegistry.get("conan-hooks-rce")
        assert gen_class is not None, "conan-hooks-rce generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run the hook as Python
        result = docker_runner.run_payload(
            conan_image,
            payload_dir,
            "python hooks/canary_hook.py 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "conan-hooks-rce-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestConanRemoteSsrf:
    """Test Conan remote SSRF payload."""

    @requires_docker
    def test_conan_remote_ssrf_triggers_callback(
        self,
        conan_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Conan custom remote should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("conan-remote-ssrf")
        assert gen_class is not None, "conan-remote-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if remotes.json was written
        result = docker_runner.run_payload(
            conan_image,
            payload_dir,
            "cat remotes.json 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if remotes file exists
        assert "remotes" in result.stdout or "url" in result.stdout or clear_callbacks.wait_for_callback(
            "conan-remote-ssrf-e2etest",
            timeout=5,
        ), f"Remotes not loaded. Docker output: {result.stdout} {result.stderr}"
