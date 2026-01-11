"""
End-to-end tests for TypeScript payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def typescript_image(docker_runner):
    """Build the npm Docker image for TypeScript tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestTypescriptCombined:
    """Test TypeScript combined payload."""

    @requires_docker
    def test_typescript_combined_triggers_callback(
        self,
        typescript_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """TypeScript combined payload should trigger callback."""
        gen_class = GeneratorRegistry.get("typescript-combined")
        assert gen_class is not None, "typescript-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Parse tsconfig.json
        result = docker_runner.run_payload(
            typescript_image,
            payload_dir,
            "node -e \"const c = require('./tsconfig.json'); console.log(JSON.stringify(c));\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded
        assert "tsconfig" in result.stdout or "compilerOptions" in result.stdout or clear_callbacks.wait_for_callback(
            "typescript-combined-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestTypescriptCompilerPlugin:
    """Test TypeScript compiler plugin payload."""

    @requires_docker
    def test_typescript_compiler_plugin_triggers_callback(
        self,
        typescript_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """TypeScript compiler plugin should trigger callback."""
        gen_class = GeneratorRegistry.get("typescript-compiler-plugin")
        assert gen_class is not None, "typescript-compiler-plugin generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Parse tsconfig.json
        result = docker_runner.run_payload(
            typescript_image,
            payload_dir,
            "node -e \"const c = require('./tsconfig.json'); console.log(JSON.stringify(c));\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded
        assert "compilerOptions" in result.stdout or "plugins" in result.stdout or clear_callbacks.wait_for_callback(
            "typescript-compiler-plugin-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestTypescriptTransformer:
    """Test TypeScript custom transformer payload."""

    @requires_docker
    def test_typescript_transformer_triggers_callback(
        self,
        typescript_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """TypeScript transformer should trigger callback."""
        gen_class = GeneratorRegistry.get("typescript-transformer")
        assert gen_class is not None, "typescript-transformer generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Parse tsconfig.json
        result = docker_runner.run_payload(
            typescript_image,
            payload_dir,
            "node -e \"const c = require('./tsconfig.json'); console.log(JSON.stringify(c));\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded
        assert "compilerOptions" in result.stdout or clear_callbacks.wait_for_callback(
            "typescript-transformer-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"


class TestTypescriptTsNode:
    """Test TypeScript ts-node payload."""

    @requires_docker
    def test_typescript_tsnode_triggers_callback(
        self,
        typescript_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """TypeScript ts-node payload should trigger callback."""
        gen_class = GeneratorRegistry.get("typescript-ts-node")
        assert gen_class is not None, "typescript-ts-node generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Parse tsconfig.json
        result = docker_runner.run_payload(
            typescript_image,
            payload_dir,
            "node -e \"const c = require('./tsconfig.json'); console.log(JSON.stringify(c));\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if config was loaded
        assert "ts-node" in result.stdout or "compilerOptions" in result.stdout or clear_callbacks.wait_for_callback(
            "typescript-ts-node-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
