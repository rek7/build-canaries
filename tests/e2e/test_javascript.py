"""
End-to-end tests for JavaScript config file payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def javascript_image(docker_runner):
    """Build the npm Docker image for JavaScript config tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestBabelConfig:
    """Test babel.config.js payload."""

    @requires_docker
    def test_babel_config_triggers_callback(
        self,
        javascript_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """babel.config.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("javascript-babel-config")
        assert gen_class is not None, "javascript-babel-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load babel.config.js
        result = docker_runner.run_payload(
            javascript_image,
            payload_dir,
            "node -e \"require('./babel.config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "javascript-babel-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestPostcssConfig:
    """Test postcss.config.js payload."""

    @requires_docker
    def test_postcss_config_triggers_callback(
        self,
        javascript_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """postcss.config.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("javascript-postcss-config")
        assert gen_class is not None, "javascript-postcss-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load postcss.config.js
        result = docker_runner.run_payload(
            javascript_image,
            payload_dir,
            "node -e \"require('./postcss.config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "javascript-postcss-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestTailwindConfig:
    """Test tailwind.config.js payload."""

    @requires_docker
    def test_tailwind_config_triggers_callback(
        self,
        javascript_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """tailwind.config.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("javascript-tailwind-config")
        assert gen_class is not None, "javascript-tailwind-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load tailwind.config.js
        result = docker_runner.run_payload(
            javascript_image,
            payload_dir,
            "node -e \"require('./tailwind.config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "javascript-tailwind-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestEsmInit:
    """Test ESM module initialization payload."""

    @requires_docker
    def test_esm_init_triggers_callback(
        self,
        javascript_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """ESM module initialization should trigger callback."""
        gen_class = GeneratorRegistry.get("javascript-esm-init")
        assert gen_class is not None, "javascript-esm-init generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json with type: module
        (payload_dir / "package.json").write_text('{"name": "test", "type": "module"}')

        # Import ESM module
        result = docker_runner.run_payload(
            javascript_image,
            payload_dir,
            "node canary.mjs 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "javascript-esm-init-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestIndexEntrypoint:
    """Test index.js entrypoint payload."""

    @requires_docker
    def test_index_entrypoint_triggers_callback(
        self,
        javascript_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """index.js module initialization should trigger callback."""
        gen_class = GeneratorRegistry.get("javascript-index-entrypoint")
        assert gen_class is not None, "javascript-index-entrypoint generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test", "main": "index.js"}')

        # Require the module
        result = docker_runner.run_payload(
            javascript_image,
            payload_dir,
            "node -e \"require('.')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "javascript-index-entrypoint-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestLintStagedConfig:
    """Test lint-staged.config.js payload."""

    @requires_docker
    def test_lint_staged_config_triggers_callback(
        self,
        javascript_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """lint-staged.config.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("javascript-lint-staged-config")
        assert gen_class is not None, "javascript-lint-staged-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load lint-staged.config.js
        result = docker_runner.run_payload(
            javascript_image,
            payload_dir,
            "node -e \"require('./lint-staged.config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "javascript-lint-staged-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestSemanticReleaseConfig:
    """Test release.config.js payload."""

    @requires_docker
    def test_semantic_release_config_triggers_callback(
        self,
        javascript_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """release.config.js execution should trigger callback."""
        gen_class = GeneratorRegistry.get("javascript-semantic-release-config")
        assert gen_class is not None, "javascript-semantic-release-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load release.config.js
        result = docker_runner.run_payload(
            javascript_image,
            payload_dir,
            "node -e \"require('./release.config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "javascript-semantic-release-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
