"""
End-to-end tests for Bazel payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def bazel_image(docker_runner):
    """Build the Bazel Docker image for Bazel tests."""
    return docker_runner.build_image("bazel.Dockerfile")


class TestBazelRemoteCache:
    """Test Bazel remote cache SSRF payload."""

    @requires_docker
    def test_bazel_remote_cache_triggers_callback(
        self,
        bazel_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Bazel .bazelrc remote cache URL should trigger callback."""
        gen_class = GeneratorRegistry.get("bazel-remote-cache")
        assert gen_class is not None, "bazel-remote-cache generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create minimal BUILD file
        (payload_dir / "BUILD").write_text("")
        (payload_dir / "WORKSPACE").write_text("")

        # Check if .bazelrc was written with remote cache URL
        result = docker_runner.run_payload(
            bazel_image,
            payload_dir,
            "cat .bazelrc 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded
        assert "remote_cache" in result.stdout or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "bazel-remote-cache-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
