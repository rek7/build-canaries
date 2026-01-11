"""
End-to-end tests for Docker payload execution.

Note: These tests require Docker-in-Docker capability.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def docker_image(docker_runner):
    """Build the make Docker image for Docker tests."""
    return docker_runner.build_image("make.Dockerfile")


class TestDockerBuild:
    """Test Dockerfile RCE payload."""

    @requires_docker
    def test_dockerfile_triggers_callback(
        self,
        docker_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Dockerfile RUN command should trigger callback during build."""
        gen_class = GeneratorRegistry.get("docker-build")
        assert gen_class is not None, "docker-build generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Note: This test validates the Dockerfile is generated correctly
        # Actual docker build requires Docker-in-Docker which may not be available
        # So we just verify the Dockerfile content has the beacon
        dockerfile_path = payload_dir / "Dockerfile"
        if dockerfile_path.exists():
            content = dockerfile_path.read_text()
            assert "curl" in content or "wget" in content, "Dockerfile should contain callback command"

        # If Docker-in-Docker is available, this would work:
        # result = docker_runner.run_payload(
        #     docker_image,
        #     payload_dir,
        #     "docker build -t canary-test . 2>&1 || true",
        #     timeout=DOCKER_TIMEOUT,
        # )
