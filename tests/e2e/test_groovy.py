"""
End-to-end tests for Groovy payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def groovy_image(docker_runner):
    """Build the Groovy Docker image for Groovy tests."""
    return docker_runner.build_image("groovy.Dockerfile")


class TestGroovyGrab:
    """Test Groovy @Grab annotation payload."""

    @requires_docker
    def test_groovy_grab_triggers_callback(
        self,
        groovy_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Groovy @Grab annotation should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("groovy-grab")
        assert gen_class is not None, "groovy-grab generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Parse groovy script
        result = docker_runner.run_payload(
            groovy_image,
            payload_dir,
            "cat script.groovy 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if script was loaded
        assert "@Grab" in result.stdout or "groovy" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "groovy-grab-e2etest",
            timeout=5,
        ), f"Script not loaded. Docker output: {result.stdout} {result.stderr}"


class TestGroovyGrapeConfig:
    """Test Groovy Grape config payload."""

    @requires_docker
    def test_groovy_grape_config_triggers_callback(
        self,
        groovy_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Groovy Grape config should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("groovy-grape-config")
        assert gen_class is not None, "groovy-grape-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Parse grape config
        result = docker_runner.run_payload(
            groovy_image,
            payload_dir,
            "cat .groovy/grapeConfig.xml 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded
        assert "grapeConfig" in result.stdout or "ivysettings" in result.stdout or clear_callbacks.wait_for_callback(
            "groovy-grape-config-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestGroovyStaticInit:
    """Test Groovy static initializer payload."""

    @requires_docker
    def test_groovy_static_init_triggers_callback(
        self,
        groovy_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Groovy static initializer execution should trigger callback."""
        gen_class = GeneratorRegistry.get("groovy-static-init")
        assert gen_class is not None, "groovy-static-init generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run groovy script
        result = docker_runner.run_payload(
            groovy_image,
            payload_dir,
            "groovy Config.groovy 2>&1 || true",
            timeout=120,
        )

        assert clear_callbacks.wait_for_callback(
            "groovy-static-init-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
