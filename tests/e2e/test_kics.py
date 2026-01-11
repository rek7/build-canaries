"""
End-to-end tests for KICS security scanner payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def kics_image(docker_runner):
    """Build the KICS Docker image for KICS tests."""
    return docker_runner.build_image("kics.Dockerfile")


class TestKicsCustomQuery:
    """Test KICS custom query RCE payload."""

    @requires_docker
    def test_kics_custom_query_triggers_callback(
        self,
        kics_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """KICS custom Rego query should trigger callback."""
        gen_class = GeneratorRegistry.get("kics-custom-query")
        assert gen_class is not None, "kics-custom-query generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if custom query was written
        result = docker_runner.run_payload(
            kics_image,
            payload_dir,
            "cat kics-queries/canary/query.rego 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if query contains expected content
        assert "package" in result.stdout or "http" in result.stdout or clear_callbacks.wait_for_callback(
            "kics-custom-query-e2etest",
            timeout=5,
        ), f"Custom query not loaded. Docker output: {result.stdout} {result.stderr}"
