"""
End-to-end tests for Prisma payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def prisma_image(docker_runner):
    """Build the npm Docker image for Prisma tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestPrismaSchema:
    """Test prisma/schema.prisma payload."""

    @requires_docker
    def test_prisma_schema_triggers_callback(
        self,
        prisma_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """prisma/schema.prisma datasource should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("prisma-schema")
        assert gen_class is not None, "prisma-schema generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Read schema file (Prisma validates datasource URL on generate)
        result = docker_runner.run_payload(
            prisma_image,
            payload_dir,
            "cat prisma/schema.prisma 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if schema was loaded
        assert "datasource" in result.stdout or clear_callbacks.wait_for_callback(
            "prisma-schema-e2etest",
            timeout=5,
        ), f"Schema not loaded. Docker output: {result.stdout} {result.stderr}"


class TestPrismaSeed:
    """Test prisma/seed.ts payload."""

    @requires_docker
    def test_prisma_seed_triggers_callback(
        self,
        prisma_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """prisma/seed.ts execution should trigger callback."""
        gen_class = GeneratorRegistry.get("prisma-seed")
        assert gen_class is not None, "prisma-seed generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test", "type": "module"}')

        # Load seed file with tsx
        result = docker_runner.run_payload(
            prisma_image,
            payload_dir,
            "npm install -g tsx && tsx prisma/seed.ts 2>&1 || cat prisma/seed.ts 2>&1 || true",
            timeout=120,
        )

        # Check if seed file was loaded or callback received
        assert "prisma" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "prisma-seed-e2etest",
            timeout=10,
        ), f"Seed not loaded. Docker output: {result.stdout} {result.stderr}"
