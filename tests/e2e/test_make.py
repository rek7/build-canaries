"""
End-to-end tests for make/Makefile payload execution.

These tests verify that make payloads successfully execute and trigger callbacks
when processed by make in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def make_image(docker_runner):
    """Build the make Docker image for tests."""
    return docker_runner.build_image("make.Dockerfile")


class TestMakeAll:
    """Test make default target payload."""

    @requires_docker
    def test_make_triggers_callback(
        self,
        make_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Running 'make' should trigger the default target and send callback."""
        gen_class = GeneratorRegistry.get("make-all")
        assert gen_class is not None, "make-all generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run make in Docker
        result = docker_runner.run_payload(
            make_image,
            payload_dir,
            "make 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "make-all-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


# Parameterized test for all make payloads
@requires_docker
@pytest.mark.parametrize(
    "payload_id,trigger_command",
    [
        ("make-all", "make 2>&1 || true"),
    ],
)
def test_make_rce_payloads(
    payload_id,
    trigger_command,
    docker_runner,
    payload_dir,
    test_beacon,
    clear_callbacks,
):
    """Verify make RCE payloads trigger callbacks."""
    image = docker_runner.build_image("make.Dockerfile")

    gen_class = GeneratorRegistry.get(payload_id)
    assert gen_class is not None, f"{payload_id} generator not found"

    write_payload_files(payload_dir, gen_class, test_beacon)

    result = docker_runner.run_payload(
        image,
        payload_dir,
        trigger_command,
        timeout=DOCKER_TIMEOUT,
    )

    callback_pattern = f"{payload_id.replace('-', '-')}-e2etest"

    assert clear_callbacks.wait_for_callback(
        callback_pattern,
        timeout=5,
    ), f"Callback for {payload_id} not received. Output: {result.stdout[:500]}"
