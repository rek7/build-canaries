"""
End-to-end tests for Sphinx documentation payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def sphinx_image(docker_runner):
    """Build the pip Docker image for Sphinx tests."""
    return docker_runner.build_image("pip.Dockerfile")


class TestSphinxConf:
    """Test Sphinx conf.py payload."""

    @requires_docker
    def test_sphinx_conf_triggers_callback(
        self,
        sphinx_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """sphinx-build should execute conf.py and trigger callback."""
        gen_class = GeneratorRegistry.get("sphinx-conf")
        assert gen_class is not None, "sphinx-conf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create minimal docs structure
        (payload_dir / "index.rst").write_text("Test\n====\n")

        # Run sphinx
        result = docker_runner.run_payload(
            sphinx_image,
            payload_dir,
            "pip install sphinx && sphinx-build -b html . _build 2>&1 || true",
            timeout=120,
        )

        assert clear_callbacks.wait_for_callback(
            "sphinx-conf-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
