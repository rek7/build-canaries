"""
End-to-end tests for Yarn payload execution.

These tests verify that Yarn payloads successfully execute and trigger callbacks
when processed by Yarn in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def yarn_image(docker_runner):
    """Build the Yarn Docker image for tests (reuses npm.Dockerfile)."""
    return docker_runner.build_image("npm.Dockerfile")


class TestYarnRegistry:
    """Test Yarn custom registry SSRF payload."""

    @requires_docker
    def test_registry_ssrf_triggers_callback(
        self,
        yarn_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """yarn install with custom registry should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("yarn-registry")
        assert gen_class is not None, "yarn-registry generator not found"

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

        # Run yarn install
        result = docker_runner.run_payload(
            yarn_image,
            payload_dir,
            "yarn install 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "yarn-registry-e2etest",
            timeout=10,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"
