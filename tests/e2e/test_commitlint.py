"""
End-to-end tests for commitlint payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def commitlint_image(docker_runner):
    """Build the npm Docker image for commitlint tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestCommitlintConfig:
    """Test commitlint.config.js payload."""

    @requires_docker
    def test_commitlint_config_triggers_callback(
        self,
        commitlint_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """commitlint.config.js loading should trigger callback."""
        gen_class = GeneratorRegistry.get("commitlint-config")
        assert gen_class is not None, "commitlint-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Load commitlint config
        result = docker_runner.run_payload(
            commitlint_image,
            payload_dir,
            "node -e \"require('./commitlint.config.js')\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "commitlint-config-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
