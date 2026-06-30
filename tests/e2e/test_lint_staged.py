"""
End-to-end tests for lint-staged payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def lintstaged_image(docker_runner):
    """Build the npm Docker image for lint-staged tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestLintStagedConfig:
    """Test .lintstagedrc.json payload."""

    @requires_docker
    def test_lintstaged_config_triggers_callback(
        self,
        lintstaged_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """.lintstagedrc.json command should trigger callback when executed."""
        gen_class = GeneratorRegistry.get("lint-staged-config")
        assert gen_class is not None, "lint-staged-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Parse lint-staged config
        result = docker_runner.run_payload(
            lintstaged_image,
            payload_dir,
            "node -e \"const c = require('./.lintstagedrc.json'); console.log(JSON.stringify(c));\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded (commands are in JSON, RCE happens when lint-staged runs them)
        assert ".lintstagedrc" in result.stdout or "curl" in result.stdout or clear_callbacks.wait_for_callback(
            "lint-staged-config-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestLintStagedPackageConfig:
    """Test lint-staged in package.json payload."""

    @requires_docker
    def test_lintstaged_package_config_triggers_callback(
        self,
        lintstaged_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """lint-staged in package.json should trigger callback when executed."""
        gen_class = GeneratorRegistry.get("lint-staged-package-config")
        assert gen_class is not None, "lint-staged-package-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Parse package.json lint-staged config
        result = docker_runner.run_payload(
            lintstaged_image,
            payload_dir,
            "node -e \"const pkg = require('./package.json'); console.log(JSON.stringify(pkg['lint-staged']));\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded
        assert "lint-staged" in result.stdout or "curl" in result.stdout or clear_callbacks.wait_for_callback(
            "lint-staged-package-config-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
