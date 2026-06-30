"""
End-to-end tests for Go payload execution.

These tests verify that Go payloads successfully execute and trigger callbacks
when processed by Go tools in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def go_image(docker_runner):
    """Build the Go Docker image for tests."""
    return docker_runner.build_image("go.Dockerfile")


class TestGoGenerate:
    """Test go:generate RCE payload."""

    @requires_docker
    def test_generate_triggers_callback(
        self,
        go_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """go generate should execute the directive and trigger callback."""
        gen_class = GeneratorRegistry.get("go-generate")
        assert gen_class is not None, "go-generate generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a minimal go.mod file
        go_mod = """module example.com/canary

go 1.21
"""
        (payload_dir / "go.mod").write_text(go_mod)

        # Run go generate in Docker
        result = docker_runner.run_payload(
            go_image,
            payload_dir,
            "go generate ./... 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "go-generate-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


# Parameterized test for Go RCE payloads
@requires_docker
@pytest.mark.parametrize(
    "payload_id",
    [
        "go-generate",
    ],
)
def test_go_rce_payloads(
    payload_id,
    docker_runner,
    payload_dir,
    test_beacon,
    clear_callbacks,
):
    """Verify Go RCE payloads trigger callbacks."""
    image = docker_runner.build_image("go.Dockerfile")

    gen_class = GeneratorRegistry.get(payload_id)
    assert gen_class is not None, f"{payload_id} generator not found"

    write_payload_files(payload_dir, gen_class, test_beacon)

    # Create a minimal go.mod file
    go_mod = """module example.com/canary

go 1.21
"""
    (payload_dir / "go.mod").write_text(go_mod)

    result = docker_runner.run_payload(
        image,
        payload_dir,
        "go generate ./... 2>&1 || true",
        timeout=DOCKER_TIMEOUT,
    )

    callback_pattern = f"{payload_id}-e2etest"

    assert clear_callbacks.wait_for_callback(
        callback_pattern,
        timeout=5,
    ), f"Callback for {payload_id} not received. Output: {result.stdout[:500]}"
