"""
End-to-end tests for cargo/Rust payload execution.

These tests verify that cargo payloads successfully execute and trigger callbacks
when processed by cargo in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def cargo_image(docker_runner):
    """Build the cargo Docker image for tests."""
    return docker_runner.build_image("cargo.Dockerfile")


class TestCargoBuild:
    """Test cargo build.rs RCE payload."""

    @requires_docker
    def test_build_triggers_callback(
        self,
        cargo_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """cargo build should execute build.rs and trigger callback."""
        gen_class = GeneratorRegistry.get("cargo-build")
        assert gen_class is not None, "cargo-build generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a minimal Cargo.toml with build script reference
        cargo_toml = """[package]
name = "canary-test"
version = "0.1.0"
edition = "2021"
build = "build.rs"

[lib]
path = "src/lib.rs"
"""
        (payload_dir / "Cargo.toml").write_text(cargo_toml)

        # Create minimal lib.rs
        (payload_dir / "src").mkdir(parents=True, exist_ok=True)
        (payload_dir / "src" / "lib.rs").write_text("// Empty library\n")

        # Run cargo build in Docker
        result = docker_runner.run_payload(
            cargo_image,
            payload_dir,
            "cargo build 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "cargo-build-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


# Parameterized test for all cargo payloads
@requires_docker
@pytest.mark.parametrize(
    "payload_id",
    [
        "cargo-build",
    ],
)
def test_cargo_rce_payloads(
    payload_id,
    docker_runner,
    payload_dir,
    test_beacon,
    clear_callbacks,
):
    """Verify cargo RCE payloads trigger callbacks."""
    image = docker_runner.build_image("cargo.Dockerfile")

    gen_class = GeneratorRegistry.get(payload_id)
    assert gen_class is not None, f"{payload_id} generator not found"

    write_payload_files(payload_dir, gen_class, test_beacon)

    # Create minimal Cargo.toml with build script reference
    cargo_toml = """[package]
name = "canary-test"
version = "0.1.0"
edition = "2021"
build = "build.rs"

[lib]
path = "src/lib.rs"
"""
    (payload_dir / "Cargo.toml").write_text(cargo_toml)
    (payload_dir / "src").mkdir(parents=True, exist_ok=True)
    (payload_dir / "src" / "lib.rs").write_text("// Empty library\n")

    result = docker_runner.run_payload(
        image,
        payload_dir,
        "cargo build 2>&1 || true",
        timeout=DOCKER_TIMEOUT,
    )

    callback_pattern = f"{payload_id}-e2etest"

    assert clear_callbacks.wait_for_callback(
        callback_pattern,
        timeout=10,
    ), f"Callback for {payload_id} not received. Output: {result.stdout[:500]}"
