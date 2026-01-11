"""
End-to-end tests for npm/Node.js payload execution.

These tests verify that npm payloads successfully execute and trigger callbacks
when processed by npm in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def npm_image(docker_runner):
    """Build the npm Docker image for tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestNpmPreinstall:
    """Test npm preinstall script payload."""

    @requires_docker
    def test_preinstall_triggers_callback(
        self,
        npm_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """npm install should trigger preinstall script and send callback."""
        # Get the preinstall generator
        gen_class = GeneratorRegistry.get("npm-preinstall")
        assert gen_class is not None, "npm-preinstall generator not found"

        # Generate payload files
        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run npm install in Docker
        result = docker_runner.run_payload(
            npm_image,
            payload_dir,
            "npm install --ignore-scripts=false 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check for callback
        assert clear_callbacks.wait_for_callback(
            "npm-preinstall-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestNpmPostinstall:
    """Test npm postinstall script payload."""

    @requires_docker
    def test_postinstall_triggers_callback(
        self,
        npm_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """npm install should trigger postinstall script and send callback."""
        gen_class = GeneratorRegistry.get("npm-postinstall")
        assert gen_class is not None, "npm-postinstall generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        result = docker_runner.run_payload(
            npm_image,
            payload_dir,
            "npm install --ignore-scripts=false 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "npm-postinstall-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestNpmRegistry:
    """Test npm registry SSRF payload."""

    @requires_docker
    def test_registry_ssrf_triggers_callback(
        self,
        npm_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """npm install with custom registry should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("npm-registry")
        assert gen_class is not None, "npm-registry generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a minimal package.json so npm has something to install
        (payload_dir / "package.json").write_text('{"name": "test", "version": "1.0.0"}')

        # Run npm install - it will try to reach the custom registry
        result = docker_runner.run_payload(
            npm_image,
            payload_dir,
            "npm install 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "npm-registry-e2etest",
            timeout=5,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"


class TestNpmCombined:
    """Test combined npm payload with multiple triggers."""

    @requires_docker
    def test_combined_triggers_preinstall_callback(
        self,
        npm_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Combined npm payload should trigger preinstall callback."""
        gen_class = GeneratorRegistry.get("npm-combined")
        assert gen_class is not None, "npm-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        result = docker_runner.run_payload(
            npm_image,
            payload_dir,
            "npm install --ignore-scripts=false 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Combined payload should trigger preinstall
        assert clear_callbacks.wait_for_callback(
            "npm-preinstall-e2etest",
            timeout=5,
        ), f"Expected preinstall callback not received. Docker output: {result.stdout} {result.stderr}"


# Parameterized test for all npm RCE payloads
@requires_docker
@pytest.mark.parametrize(
    "payload_id",
    [
        "npm-preinstall",
        "npm-postinstall",
    ],
)
def test_npm_rce_payloads(
    payload_id,
    docker_runner,
    payload_dir,
    test_beacon,
    clear_callbacks,
):
    """Verify npm RCE payloads trigger callbacks."""
    # Build image once (cached by docker_runner)
    image = docker_runner.build_image("npm.Dockerfile")

    gen_class = GeneratorRegistry.get(payload_id)
    assert gen_class is not None, f"{payload_id} generator not found"

    write_payload_files(payload_dir, gen_class, test_beacon)

    result = docker_runner.run_payload(
        image,
        payload_dir,
        "npm install --ignore-scripts=false 2>&1 || true",
        timeout=DOCKER_TIMEOUT,
    )

    # Extract expected callback pattern from payload_id
    callback_pattern = f"{payload_id.replace('-', '-')}-e2etest"

    assert clear_callbacks.wait_for_callback(
        callback_pattern,
        timeout=5,
    ), f"Callback for {payload_id} not received. Output: {result.stdout[:500]}"
