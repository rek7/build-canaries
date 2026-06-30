"""
End-to-end tests for Gulp build system payload execution.

These tests verify that Gulp payloads successfully execute and trigger callbacks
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
def gulp_image(docker_runner):
    """Build the npm Docker image for Gulp tests."""
    return docker_runner.build_image("npm.Dockerfile")


class TestGulpfile:
    """Test Gulp gulpfile.js payload."""

    @requires_docker
    def test_gulpfile_triggers_callback(
        self,
        gulp_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Running gulp should execute gulpfile.js and trigger callback."""
        gen_class = GeneratorRegistry.get("gulp-gulpfile")
        assert gen_class is not None, "gulp-gulpfile generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create package.json
        package_json = """{
    "name": "canary-test",
    "version": "1.0.0"
}
"""
        (payload_dir / "package.json").write_text(package_json)

        # Run gulp (the gulpfile.js executes on load)
        result = docker_runner.run_payload(
            gulp_image,
            payload_dir,
            "node gulpfile.js 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "gulp-gulpfile-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
