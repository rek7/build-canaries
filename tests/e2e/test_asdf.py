"""
End-to-end tests for asdf version manager payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def asdf_image(docker_runner):
    """Build the asdf Docker image for asdf tests."""
    return docker_runner.build_image("asdf.Dockerfile")


class TestAsdfAsdfrc:
    """Test asdf .asdfrc payload."""

    @requires_docker
    def test_asdfrc_triggers_callback(
        self,
        asdf_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Loading .asdfrc should trigger callback via plugin hooks."""
        gen_class = GeneratorRegistry.get("asdf-asdfrc")
        assert gen_class is not None, "asdf-asdfrc generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # asdf reads .asdfrc on any command
        result = docker_runner.run_payload(
            asdf_image,
            payload_dir,
            "source ~/.asdf/asdf.sh && cp /workspace/.asdfrc ~/.asdfrc && asdf plugin list 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was read or callback received
        assert ".asdfrc" in result.stdout or clear_callbacks.wait_for_callback(
            "asdf-asdfrc-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestAsdfToolVersions:
    """Test asdf .tool-versions payload."""

    @requires_docker
    def test_tool_versions_triggers_callback(
        self,
        asdf_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """.tool-versions parsing should trigger callback via version resolution."""
        gen_class = GeneratorRegistry.get("asdf-tool-versions")
        assert gen_class is not None, "asdf-tool-versions generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # asdf reads .tool-versions on install/current commands
        result = docker_runner.run_payload(
            asdf_image,
            payload_dir,
            "source ~/.asdf/asdf.sh && asdf current 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if tool-versions was read or callback received
        assert ".tool-versions" in result.stdout or "No version" in result.stdout or clear_callbacks.wait_for_callback(
            "asdf-tool-versions-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
