"""
End-to-end tests for Deno payload execution.

These tests verify that Deno payloads successfully execute and trigger callbacks
when processed by Deno in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def deno_image(docker_runner):
    """Build the Deno Docker image for tests."""
    return docker_runner.build_image("deno.Dockerfile")


class TestDenoConfig:
    """Test Deno deno.json task RCE payload."""

    @requires_docker
    def test_deno_task_triggers_callback(
        self,
        deno_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """deno task should execute and trigger callback."""
        gen_class = GeneratorRegistry.get("deno-config")
        assert gen_class is not None, "deno-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run deno task in Docker
        result = docker_runner.run_payload(
            deno_image,
            payload_dir,
            "deno task build 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "deno-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestDenoImportMap:
    """Test Deno import_map.json SSRF payload."""

    @requires_docker
    def test_import_map_ssrf_triggers_callback(
        self,
        deno_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """deno run with import map should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("deno-import-map")
        assert gen_class is not None, "deno-import-map generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a main.ts that imports from the mapped module
        main_ts = """import "canary";
console.log("Hello");
"""
        (payload_dir / "main.ts").write_text(main_ts)

        # Run deno with import map
        result = docker_runner.run_payload(
            deno_image,
            payload_dir,
            "deno run --import-map=import_map.json main.ts 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "deno-import-map-e2etest",
            timeout=5,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"
