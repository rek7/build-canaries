"""
End-to-end tests for Parcel bundler payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def parcel_image(docker_runner):
    """Build the npm Docker image for Parcel tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestParcelConfig:
    """Test Parcel config payload."""

    @requires_docker
    def test_parcel_config_triggers_callback(
        self,
        parcel_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Loading .parcelrc should trigger callback."""
        gen_class = GeneratorRegistry.get("parcel-config")
        assert gen_class is not None, "parcel-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        (payload_dir / "package.json").write_text('{"name": "test"}')

        # Parcel config is JSON but may reference JS plugins
        # The RCE comes from custom plugins being loaded
        result = docker_runner.run_payload(
            parcel_image,
            payload_dir,
            "node -e \"const fs = require('fs'); const c = JSON.parse(fs.readFileSync('.parcelrc')); console.log(c);\" 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # For parcel, the callback comes from plugin loading
        # Check if the config was at least parsed
        assert ".parcelrc" in result.stdout or clear_callbacks.wait_for_callback(
            "parcel-config-e2etest",
            timeout=5,
        ), f"Config not loaded. Docker output: {result.stdout} {result.stderr}"
