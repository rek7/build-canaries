"""
End-to-end tests for Storybook payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def storybook_image(docker_runner):
    """Build the npm Docker image for Storybook tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestStorybookMain:
    """Test .storybook/main.js payload."""

    @requires_docker
    def test_storybook_main_triggers_callback(
        self,
        storybook_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """.storybook/main.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("storybook-main")
        assert gen_class is not None, "storybook-main generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load storybook main.js
        result = docker_runner.run_payload(
            storybook_image,
            payload_dir,
            "node -e \"require('./.storybook/main.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "storybook-main-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestStorybookPreview:
    """Test .storybook/preview.js payload."""

    @requires_docker
    def test_storybook_preview_triggers_callback(
        self,
        storybook_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """.storybook/preview.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("storybook-preview")
        assert gen_class is not None, "storybook-preview generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load storybook preview.js
        result = docker_runner.run_payload(
            storybook_image,
            payload_dir,
            "node -e \"require('./.storybook/preview.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "storybook-preview-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
