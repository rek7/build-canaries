"""
End-to-end tests for MkDocs payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def mkdocs_image(docker_runner):
    """Build the pip Docker image for MkDocs tests."""
    return docker_runner.build_image("pip.Dockerfile")


class TestMkDocsHooks:
    """Test MkDocs hooks payload."""

    @requires_docker
    def test_mkdocs_hooks_triggers_callback(
        self,
        mkdocs_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """mkdocs build should load hooks and trigger callback."""
        gen_class = GeneratorRegistry.get("mkdocs-hooks")
        assert gen_class is not None, "mkdocs-hooks generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create minimal docs
        (payload_dir / "docs").mkdir(exist_ok=True)
        (payload_dir / "docs" / "index.md").write_text("# Test\n")

        # Run mkdocs build
        result = docker_runner.run_payload(
            mkdocs_image,
            payload_dir,
            "pip install mkdocs && mkdocs build 2>&1 || true",
            timeout=120,
        )

        assert clear_callbacks.wait_for_callback(
            "mkdocs-hooks-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
