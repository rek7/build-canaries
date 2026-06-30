"""
End-to-end tests for Horusec security scanner payload execution.

These tests verify that Horusec payloads successfully execute and trigger callbacks
when processed by Horusec in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def horusec_image(docker_runner):
    """Build the Horusec Docker image for tests."""
    return docker_runner.build_image("horusec.Dockerfile")


class TestHorusecCombined:
    """Test Horusec combined payload (auto-loads horusec-config.json)."""

    @requires_docker
    def test_horusec_combined_ssrf(
        self,
        horusec_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Horusec with default config triggers SSRF to API endpoint."""
        gen_class = GeneratorRegistry.get("horusec-combined")
        assert gen_class is not None, "horusec-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a minimal file for Horusec to scan
        (payload_dir / "main.py").write_text("password = 'secret123'")

        # Run horusec start - it will auto-load horusec-config.json
        result = docker_runner.run_payload(
            horusec_image,
            payload_dir,
            "horusec start -D 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Horusec will attempt to contact the configured horusecCliHorusecApiUri
        assert clear_callbacks.wait_for_callback(
            "horusec-combined-e2etest",
            timeout=10,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"
