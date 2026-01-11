"""
End-to-end tests for pnpm payload execution.

These tests verify that pnpm payloads successfully execute and trigger callbacks
when processed by pnpm in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def pnpm_image(docker_runner):
    """Build the pnpm Docker image for tests (reuses npm.Dockerfile)."""
    return docker_runner.build_image("npm.Dockerfile")


class TestPnpmPnpmfile:
    """Test pnpm .pnpmfile.cjs RCE payload."""

    @requires_docker
    def test_pnpmfile_triggers_callback(
        self,
        pnpm_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """.pnpmfile.cjs should execute during pnpm install and trigger callback."""
        gen_class = GeneratorRegistry.get("pnpm-pnpmfile")
        assert gen_class is not None, "pnpm-pnpmfile generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a minimal package.json
        package_json = """{
    "name": "canary-test",
    "version": "1.0.0",
    "dependencies": {}
}
"""
        (payload_dir / "package.json").write_text(package_json)

        # Run pnpm install in Docker
        result = docker_runner.run_payload(
            pnpm_image,
            payload_dir,
            "npm install -g pnpm && pnpm install 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "pnpm-pnpmfile-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestPnpmRegistry:
    """Test pnpm custom registry SSRF payload."""

    @requires_docker
    def test_registry_ssrf_triggers_callback(
        self,
        pnpm_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """pnpm install with custom registry should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("pnpm-registry")
        assert gen_class is not None, "pnpm-registry generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a package.json with a dependency
        package_json = """{
    "name": "canary-test",
    "version": "1.0.0",
    "dependencies": {
        "lodash": "^4.17.21"
    }
}
"""
        (payload_dir / "package.json").write_text(package_json)

        # Run pnpm install
        result = docker_runner.run_payload(
            pnpm_image,
            payload_dir,
            "npm install -g pnpm && pnpm install 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "pnpm-registry-e2etest",
            timeout=10,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"
