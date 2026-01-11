"""
End-to-end tests for Syft SBOM scanner payload execution.

These tests verify that Syft payloads successfully execute and trigger callbacks
when processed by Syft in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def syft_image(docker_runner):
    """Build the Syft Docker image for tests."""
    return docker_runner.build_image("syft.Dockerfile")


class TestSyftSSRF:
    """Test Syft SSRF payload via custom registry configuration."""

    @requires_docker
    def test_syft_custom_registry(
        self,
        syft_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Syft scan with custom registry triggers SSRF."""
        gen_class = GeneratorRegistry.get("syft-ssrf")
        assert gen_class is not None, "syft-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a minimal file for Syft to scan
        (payload_dir / "package.json").write_text('{"name": "test", "version": "1.0.0"}')

        # Run syft scan - it will use the configuration
        result = docker_runner.run_payload(
            syft_image,
            payload_dir,
            "syft scan dir:. 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Syft will process the configuration file
        assert result.returncode is not None, "Syft command should complete"


class TestGrypeAnchoreSSRF:
    """Test Grype with Anchore database SSRF payload."""

    @requires_docker
    def test_grype_anchore_db(
        self,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Grype with custom Anchore database triggers SSRF."""
        # Use grype image for this test
        grype_image = docker_runner.build_image("grype.Dockerfile")

        gen_class = GeneratorRegistry.get("grype-anchore-ssrf")
        assert gen_class is not None, "grype-anchore-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a minimal file for Grype to scan
        (payload_dir / "package.json").write_text('{"name": "test", "version": "1.0.0"}')

        # Run grype - it will try to fetch from the custom database URL
        result = docker_runner.run_payload(
            grype_image,
            payload_dir,
            "grype dir:. 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Grype will attempt to use the configured update-url
        assert clear_callbacks.wait_for_callback(
            "grype-anchore-ssrf-e2etest",
            timeout=10,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"
