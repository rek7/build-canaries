"""
End-to-end tests for Knex.js payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def knex_image(docker_runner):
    """Build the npm Docker image for Knex tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestKnexConfig:
    """Test knexfile.js payload."""

    @requires_docker
    def test_knex_config_triggers_callback(
        self,
        knex_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """knexfile.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("knex-config")
        assert gen_class is not None, "knex-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load knexfile.js
        result = docker_runner.run_payload(
            knex_image,
            payload_dir,
            "node -e \"require('./knexfile.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "knex-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestKnexMigration:
    """Test Knex migration payload."""

    @requires_docker
    def test_knex_migration_triggers_callback(
        self,
        knex_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Knex migration execution should trigger callback."""
        gen_class = GeneratorRegistry.get("knex-migration")
        assert gen_class is not None, "knex-migration generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load migration file
        result = docker_runner.run_payload(
            knex_image,
            payload_dir,
            "node -e \"require('./migrations/20240101000000_setup.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "knex-migration-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
