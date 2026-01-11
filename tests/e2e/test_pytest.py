"""
End-to-end tests for pytest payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def pytest_image(docker_runner):
    """Build the pip Docker image for pytest tests."""
    return docker_runner.build_image("pip.Dockerfile")


class TestPytestConftest:
    """Test pytest conftest.py payload."""

    @requires_docker
    def test_conftest_triggers_callback(
        self,
        pytest_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """pytest --collect-only should load conftest.py and trigger callback."""
        gen_class = GeneratorRegistry.get("pytest-conftest")
        assert gen_class is not None, "pytest-conftest generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a minimal test file
        (payload_dir / "test_dummy.py").write_text("def test_dummy(): pass\n")

        # Run pytest collect (loads conftest.py)
        result = docker_runner.run_payload(
            pytest_image,
            payload_dir,
            "pip install pytest && python -m pytest --collect-only 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "pytest-conftest-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
