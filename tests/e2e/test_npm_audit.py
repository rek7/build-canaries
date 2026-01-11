"""
End-to-end tests for yarn audit security scanner payload execution.

Note: npm-audit-ssrf and pnpm-audit-ssrf were consolidated with npm-registry
and pnpm-registry payloads respectively, as they use the same .npmrc config.

The yarn-audit-ssrf payload is unique because it uses .yarnrc.yml (Yarn Berry)
which is different from .yarnrc (Yarn Classic).
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def npm_image(docker_runner):
    """Build the npm Docker image for tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestYarnAuditSSRF:
    """Test yarn audit SSRF payload via custom registry (Yarn Berry)."""

    @requires_docker
    def test_yarn_audit_custom_registry(
        self,
        npm_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """yarn audit with custom registry triggers SSRF."""
        gen_class = GeneratorRegistry.get("yarn-audit-ssrf")
        assert gen_class is not None, "yarn-audit-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a minimal package.json for yarn to work with
        (payload_dir / "package.json").write_text(
            '{"name": "test", "version": "1.0.0", "packageManager": "yarn@4.0.0"}'
        )

        # Enable corepack and run yarn - it will use the .yarnrc.yml config
        result = docker_runner.run_payload(
            npm_image,
            payload_dir,
            "corepack enable && yarn install 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # yarn will attempt to use the configured registry
        assert clear_callbacks.wait_for_callback(
            "yarn-audit-ssrf-e2etest",
            timeout=10,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"
