"""
End-to-end tests for pip/Python payload execution.

These tests verify that pip payloads successfully execute and trigger callbacks
when processed by pip in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def pip_image(docker_runner):
    """Build the pip Docker image for tests."""
    return docker_runner.build_image("pip.Dockerfile")


class TestPipSetup:
    """Test pip setup.py RCE payload."""

    @requires_docker
    def test_setup_triggers_callback(
        self,
        pip_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """pip install . should execute setup.py and trigger callback."""
        gen_class = GeneratorRegistry.get("pip-setup")
        assert gen_class is not None, "pip-setup generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run pip install in Docker
        result = docker_runner.run_payload(
            pip_image,
            payload_dir,
            "pip install . 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "pip-setup-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestPipCombined:
    """Test combined pip payload."""

    @requires_docker
    def test_combined_setup_triggers_callback(
        self,
        pip_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Combined pip payload should trigger setup callback."""
        gen_class = GeneratorRegistry.get("pip-combined")
        assert gen_class is not None, "pip-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        result = docker_runner.run_payload(
            pip_image,
            payload_dir,
            "pip install . 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Combined payload triggers pip-setup beacon
        assert clear_callbacks.wait_for_callback(
            "pip-setup-e2etest",
            timeout=5,
        ), f"Expected setup callback not received. Docker output: {result.stdout} {result.stderr}"

    @requires_docker
    def test_combined_import_triggers_callback(
        self,
        pip_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Combined pip payload should trigger import callback when setup.py is imported."""
        gen_class = GeneratorRegistry.get("pip-combined")
        assert gen_class is not None, "pip-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Just importing setup.py should trigger callback
        result = docker_runner.run_payload(
            pip_image,
            payload_dir,
            "python -c 'import setup' 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "pip-import-e2etest",
            timeout=5,
        ), f"Expected import callback not received. Docker output: {result.stdout} {result.stderr}"


class TestPipRequirementsUrl:
    """Test pip requirements.txt SSRF payload."""

    @requires_docker
    def test_requirements_url_triggers_callback(
        self,
        pip_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """pip install -r requirements.txt should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("pip-req-url")
        assert gen_class is not None, "pip-req-url generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # pip will try to fetch from the URL, triggering SSRF
        result = docker_runner.run_payload(
            pip_image,
            payload_dir,
            "pip install -r requirements-url.txt 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "pip-req-url-e2etest",
            timeout=5,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"


class TestPipPyproject:
    """Test pip pyproject.toml payload."""

    @requires_docker
    def test_pyproject_triggers_callback(
        self,
        pip_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """pip install . with pyproject.toml should trigger callback."""
        gen_class = GeneratorRegistry.get("pip-pyproject")
        assert gen_class is not None, "pip-pyproject generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a README.md required by the pyproject.toml
        (payload_dir / "README.md").write_text("# Test Package")

        result = docker_runner.run_payload(
            pip_image,
            payload_dir,
            "pip install . 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "pip-pyproject-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


# Parameterized test for pip RCE payloads
@requires_docker
@pytest.mark.parametrize(
    "payload_id,trigger_command",
    [
        ("pip-setup", "pip install . 2>&1 || true"),
        ("pip-pyproject", "pip install . 2>&1 || true"),
    ],
)
def test_pip_rce_payloads(
    payload_id,
    trigger_command,
    docker_runner,
    payload_dir,
    test_beacon,
    clear_callbacks,
):
    """Verify pip RCE payloads trigger callbacks."""
    image = docker_runner.build_image("pip.Dockerfile")

    gen_class = GeneratorRegistry.get(payload_id)
    assert gen_class is not None, f"{payload_id} generator not found"

    write_payload_files(payload_dir, gen_class, test_beacon)

    # Create README.md for pyproject.toml if needed
    if payload_id == "pip-pyproject":
        (payload_dir / "README.md").write_text("# Test Package")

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
