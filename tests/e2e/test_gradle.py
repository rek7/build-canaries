"""
End-to-end tests for Gradle payload execution.

These tests verify that Gradle payloads successfully execute and trigger callbacks
when processed by Gradle in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def gradle_image(docker_runner):
    """Build the Gradle Docker image for tests."""
    return docker_runner.build_image("gradle.Dockerfile")


class TestGradleBuild:
    """Test gradle build.gradle RCE payload."""

    @requires_docker
    def test_build_triggers_callback(
        self,
        gradle_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """gradle build should execute Groovy code and trigger callback."""
        gen_class = GeneratorRegistry.get("gradle-build")
        assert gen_class is not None, "gradle-build generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create a minimal settings.gradle
        (payload_dir / "settings.gradle").write_text("rootProject.name = 'canary-test'\n")

        # Create minimal src directory structure for Java plugin
        (payload_dir / "src" / "main" / "java").mkdir(parents=True, exist_ok=True)
        (payload_dir / "src" / "main" / "java" / "Canary.java").write_text(
            "public class Canary {}\n"
        )

        # Run gradle build in Docker
        # Use --no-daemon to avoid daemon issues in Docker
        result = docker_runner.run_payload(
            gradle_image,
            payload_dir,
            "gradle build --no-daemon 2>&1 || true",
            timeout=120,  # Gradle can be slow on first run
        )

        assert clear_callbacks.wait_for_callback(
            "gradle-build-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


# Parameterized test for Gradle RCE payloads
@requires_docker
@pytest.mark.parametrize(
    "payload_id",
    [
        "gradle-build",
    ],
)
def test_gradle_rce_payloads(
    payload_id,
    docker_runner,
    payload_dir,
    test_beacon,
    clear_callbacks,
):
    """Verify Gradle RCE payloads trigger callbacks."""
    image = docker_runner.build_image("gradle.Dockerfile")

    gen_class = GeneratorRegistry.get(payload_id)
    assert gen_class is not None, f"{payload_id} generator not found"

    write_payload_files(payload_dir, gen_class, test_beacon)

    # Create minimal Gradle project structure
    (payload_dir / "settings.gradle").write_text("rootProject.name = 'canary-test'\n")
    (payload_dir / "src" / "main" / "java").mkdir(parents=True, exist_ok=True)
    (payload_dir / "src" / "main" / "java" / "Canary.java").write_text(
        "public class Canary {}\n"
    )

    result = docker_runner.run_payload(
        image,
        payload_dir,
        "gradle build --no-daemon 2>&1 || true",
        timeout=120,
    )

    callback_pattern = f"{payload_id}-e2etest"

    assert clear_callbacks.wait_for_callback(
        callback_pattern,
        timeout=10,
    ), f"Callback for {payload_id} not received. Output: {result.stdout[:500]}"
