"""
End-to-end tests for Bun runtime payload execution.

These tests verify that Bun payloads successfully execute and trigger callbacks
when processed by Bun in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def bun_image(docker_runner):
    """Build the Bun Docker image for tests."""
    return docker_runner.build_image("bun.Dockerfile")


class TestBunPreload:
    """Test Bun preload RCE payload."""

    @requires_docker
    def test_preload_triggers_callback(
        self,
        bun_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """bun run should execute preload script and trigger callback."""
        gen_class = GeneratorRegistry.get("bun-preload")
        assert gen_class is not None, "bun-preload generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a minimal package.json and entry script
        package_json = """{
    "name": "canary-test",
    "version": "1.0.0",
    "scripts": {
        "start": "bun run index.ts"
    }
}
"""
        (payload_dir / "package.json").write_text(package_json)
        (payload_dir / "index.ts").write_text("console.log('Hello from canary');\n")

        # Run bun with a script that will trigger preload
        result = docker_runner.run_payload(
            bun_image,
            payload_dir,
            "bun run index.ts 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "bun-preload-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestBunBunfig:
    """Test Bun bunfig.toml SSRF payload."""

    @requires_docker
    def test_bunfig_ssrf_triggers_callback(
        self,
        bun_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """bun install with custom registry should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("bun-bunfig")
        assert gen_class is not None, "bun-bunfig generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a package.json with a dependency that will trigger registry lookup
        package_json = """{
    "name": "canary-test",
    "version": "1.0.0",
    "dependencies": {
        "lodash": "^4.17.21"
    }
}
"""
        (payload_dir / "package.json").write_text(package_json)

        # Run bun install - it will try to reach the custom registry
        result = docker_runner.run_payload(
            bun_image,
            payload_dir,
            "bun install 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "bun-bunfig-e2etest",
            timeout=5,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"


class TestBunCombined:
    """Test combined Bun payload with multiple triggers."""

    @requires_docker
    def test_combined_triggers_preload_callback(
        self,
        bun_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Combined Bun payload should trigger preload callback."""
        gen_class = GeneratorRegistry.get("bun-combined")
        assert gen_class is not None, "bun-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create minimal package.json and entry script
        package_json = """{
    "name": "canary-test",
    "version": "1.0.0"
}
"""
        (payload_dir / "package.json").write_text(package_json)
        (payload_dir / "index.ts").write_text("console.log('Hello from canary');\n")

        result = docker_runner.run_payload(
            bun_image,
            payload_dir,
            "bun run index.ts 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Combined payload should trigger preload callback
        assert clear_callbacks.wait_for_callback(
            "bun-preload-e2etest",
            timeout=5,
        ), f"Expected preload callback not received. Docker output: {result.stdout} {result.stderr}"


# Parameterized test for Bun payloads
@requires_docker
@pytest.mark.parametrize(
    "payload_id,trigger_command",
    [
        ("bun-preload", "bun run index.ts 2>&1 || true"),
    ],
)
def test_bun_rce_payloads(
    payload_id,
    trigger_command,
    docker_runner,
    payload_dir,
    test_beacon,
    clear_callbacks,
):
    """Verify Bun RCE payloads trigger callbacks."""
    image = docker_runner.build_image("bun.Dockerfile")

    gen_class = GeneratorRegistry.get(payload_id)
    assert gen_class is not None, f"{payload_id} generator not found"

    write_payload_files(payload_dir, gen_class, test_beacon)

    # Create minimal package.json and entry script
    package_json = """{
    "name": "canary-test",
    "version": "1.0.0"
}
"""
    (payload_dir / "package.json").write_text(package_json)
    (payload_dir / "index.ts").write_text("console.log('Hello from canary');\n")

    result = docker_runner.run_payload(
        image,
        payload_dir,
        trigger_command,
        timeout=DOCKER_TIMEOUT,
    )

    callback_pattern = f"{payload_id}-e2etest"

    assert clear_callbacks.wait_for_callback(
        callback_pattern,
        timeout=5,
    ), f"Callback for {payload_id} not received. Output: {result.stdout[:500]}"
