"""
End-to-end tests for Meson build system payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def meson_image(docker_runner):
    """Build the Meson Docker image for tests."""
    return docker_runner.build_image("meson.Dockerfile")


class TestMesonRunCommand:
    """Test Meson run_command payload."""

    @requires_docker
    def test_meson_run_command_triggers_callback(
        self,
        meson_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """meson setup should execute run_command and trigger callback."""
        gen_class = GeneratorRegistry.get("meson-run-command")
        assert gen_class is not None, "meson-run-command generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run meson setup
        result = docker_runner.run_payload(
            meson_image,
            payload_dir,
            "meson setup builddir 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "meson-run-command-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestMesonCustomTarget:
    """Test Meson custom_target payload."""

    @requires_docker
    def test_meson_custom_target_triggers_callback(
        self,
        meson_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """meson setup should process custom_target and trigger callback."""
        gen_class = GeneratorRegistry.get("meson-custom-target")
        assert gen_class is not None, "meson-custom-target generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run meson setup and compile
        result = docker_runner.run_payload(
            meson_image,
            payload_dir,
            "meson setup builddir && meson compile -C builddir 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "meson-custom-target-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
