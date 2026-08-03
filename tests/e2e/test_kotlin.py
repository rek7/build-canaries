"""
End-to-end tests for Kotlin/Gradle payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def kotlin_image(docker_runner):
    """Build the Gradle Docker image for Kotlin tests."""
    return docker_runner.build_image("gradle.Dockerfile")


class TestKotlinBuildGradleKts:
    """Test Kotlin build.gradle.kts payload."""

    @requires_docker
    def test_build_gradle_kts_triggers_callback(
        self,
        kotlin_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """gradle build should execute build.gradle.kts and trigger callback."""
        gen_class = GeneratorRegistry.get("kotlin-build-gradle-kts")
        assert gen_class is not None, "kotlin-build-gradle-kts generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create settings.gradle.kts
        (payload_dir / "settings.gradle.kts").write_text('rootProject.name = "canary-test"\n')

        # Run gradle
        result = docker_runner.run_payload(
            kotlin_image,
            payload_dir,
            "gradle build --no-daemon 2>&1 || true",
            timeout=180,
        )

        assert clear_callbacks.wait_for_callback(
            "kotlin-build-gradle-kts-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestKotlinSettingsGradleKts:
    """Test Kotlin settings.gradle.kts payload."""

    @requires_docker
    def test_settings_gradle_kts_triggers_callback(
        self,
        kotlin_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Any Gradle command should execute settings.gradle.kts and trigger callback."""
        gen_class = GeneratorRegistry.get("kotlin-settings-gradle-kts")
        assert gen_class is not None, "kotlin-settings-gradle-kts generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        result = docker_runner.run_payload(
            kotlin_image,
            payload_dir,
            "gradle tasks --no-daemon 2>&1 || true",
            timeout=180,
        )

        assert clear_callbacks.wait_for_callback(
            "kotlin-settings-gradle-kts-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
