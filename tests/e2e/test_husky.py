"""
End-to-end tests for Husky git hooks payload execution.

These tests verify that Husky payloads successfully execute and trigger callbacks
when processed in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def husky_image(docker_runner):
    """Build the npm Docker image for Husky tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestHuskyPrecommit:
    """Test Husky pre-commit hook payload."""

    @requires_docker
    def test_husky_triggers_callback(
        self,
        husky_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Husky pre-commit hook should trigger callback on git commit."""
        gen_class = GeneratorRegistry.get("husky-precommit")
        assert gen_class is not None, "husky-precommit generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json with husky
        package_json = """{
    "name": "canary-test",
    "version": "1.0.0",
    "devDependencies": {
        "husky": "^8.0.0"
    }
}
"""
        (payload_dir / "package.json").write_text(package_json)

        # Initialize git repo and run husky install, then trigger pre-commit
        result = docker_runner.run_payload(
            husky_image,
            payload_dir,
            """
            git init &&
            git config user.email "test@test.com" &&
            git config user.name "Test" &&
            chmod +x .husky/pre-commit &&
            ./.husky/pre-commit 2>&1 || true
            """,
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "husky-precommit-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
