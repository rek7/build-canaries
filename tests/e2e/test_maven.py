"""
End-to-end tests for Maven payload execution.

These tests verify that Maven payloads successfully execute and trigger callbacks
when processed by Maven in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def maven_image(docker_runner):
    """Build the Maven Docker image for tests."""
    return docker_runner.build_image("maven.Dockerfile")


class TestMavenPom:
    """Test Maven pom.xml RCE payload."""

    @requires_docker
    def test_pom_triggers_callback(
        self,
        maven_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """mvn compile should execute pom.xml plugin and trigger callback."""
        gen_class = GeneratorRegistry.get("maven-pom")
        assert gen_class is not None, "maven-pom generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create minimal src directory structure
        (payload_dir / "src" / "main" / "java").mkdir(parents=True, exist_ok=True)
        (payload_dir / "src" / "main" / "java" / "Canary.java").write_text(
            "public class Canary {}\n"
        )

        # Run mvn compile in Docker (longer timeout for Maven)
        result = docker_runner.run_payload(
            maven_image,
            payload_dir,
            "mvn compile -B 2>&1 || true",
            timeout=180,  # Maven is slow on first run
        )

        assert clear_callbacks.wait_for_callback(
            "maven-pom-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
