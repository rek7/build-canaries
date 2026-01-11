"""
End-to-end tests for composer/PHP payload execution.

These tests verify that composer payloads successfully execute and trigger callbacks
when processed by composer in a Docker container.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def composer_image(docker_runner):
    """Build the composer Docker image for tests."""
    return docker_runner.build_image("composer.Dockerfile")


class TestComposerScript:
    """Test composer script RCE payload."""

    @requires_docker
    def test_script_triggers_callback(
        self,
        composer_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """composer install should execute post-install script and trigger callback."""
        gen_class = GeneratorRegistry.get("composer-script")
        assert gen_class is not None, "composer-script generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run composer install in Docker
        # Note: --no-interaction prevents prompts, --no-plugins avoids plugin issues
        result = docker_runner.run_payload(
            composer_image,
            payload_dir,
            "composer install --no-interaction --no-plugins 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "composer-script-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestComposerRepo:
    """Test composer repository SSRF payload."""

    @requires_docker
    def test_repo_ssrf_triggers_callback(
        self,
        composer_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """composer install with custom repo should trigger SSRF callback."""
        gen_class = GeneratorRegistry.get("composer-repo")
        assert gen_class is not None, "composer-repo generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run composer install - it will try to reach the custom repository
        result = docker_runner.run_payload(
            composer_image,
            payload_dir,
            "composer install --no-interaction --no-plugins 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "composer-repo-e2etest",
            timeout=5,
        ), f"Expected SSRF callback not received. Docker output: {result.stdout} {result.stderr}"


class TestComposerCombined:
    """Test combined composer payload with multiple triggers."""

    @requires_docker
    def test_combined_triggers_script_callback(
        self,
        composer_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Combined composer payload should trigger script callback."""
        gen_class = GeneratorRegistry.get("composer-combined")
        assert gen_class is not None, "composer-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        result = docker_runner.run_payload(
            composer_image,
            payload_dir,
            "composer install --no-interaction --no-plugins 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Combined payload should trigger at least one of the callbacks
        # Check for script callback (most reliable for RCE)
        assert clear_callbacks.wait_for_callback(
            "composer-pre-install-e2etest",
            timeout=5,
        ) or clear_callbacks.wait_for_callback(
            "composer-post-install-e2etest",
            timeout=1,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


# Parameterized test for composer RCE payloads
@requires_docker
@pytest.mark.parametrize(
    "payload_id",
    [
        "composer-script",
    ],
)
def test_composer_rce_payloads(
    payload_id,
    docker_runner,
    payload_dir,
    test_beacon,
    clear_callbacks,
):
    """Verify composer RCE payloads trigger callbacks."""
    image = docker_runner.build_image("composer.Dockerfile")

    gen_class = GeneratorRegistry.get(payload_id)
    assert gen_class is not None, f"{payload_id} generator not found"

    write_payload_files(payload_dir, gen_class, test_beacon)

    result = docker_runner.run_payload(
        image,
        payload_dir,
        "composer install --no-interaction --no-plugins 2>&1 || true",
        timeout=DOCKER_TIMEOUT,
    )

    callback_pattern = f"{payload_id}-e2etest"

    assert clear_callbacks.wait_for_callback(
        callback_pattern,
        timeout=5,
    ), f"Callback for {payload_id} not received. Output: {result.stdout[:500]}"
