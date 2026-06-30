"""
End-to-end tests for Git hooks payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def git_image(docker_runner):
    """Build the make Docker image for Git tests (has git installed)."""
    return docker_runner.build_image("make.Dockerfile")


class TestGitPreCommit:
    """Test Git pre-commit hook payload."""

    @requires_docker
    def test_pre_commit_triggers_callback(
        self,
        git_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Git pre-commit hook should trigger callback."""
        gen_class = GeneratorRegistry.get("git-pre-commit")
        assert gen_class is not None, "git-pre-commit generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Initialize git repo and run pre-commit hook directly
        result = docker_runner.run_payload(
            git_image,
            payload_dir,
            """
            git init &&
            git config user.email "test@test.com" &&
            git config user.name "Test" &&
            chmod +x .git/hooks/pre-commit &&
            .git/hooks/pre-commit 2>&1 || true
            """,
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "git-pre-commit-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestGitPostCheckout:
    """Test Git post-checkout hook payload."""

    @requires_docker
    def test_post_checkout_triggers_callback(
        self,
        git_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Git post-checkout hook should trigger callback."""
        gen_class = GeneratorRegistry.get("git-post-checkout")
        assert gen_class is not None, "git-post-checkout generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Initialize git repo and run post-checkout hook directly
        result = docker_runner.run_payload(
            git_image,
            payload_dir,
            """
            git init &&
            git config user.email "test@test.com" &&
            git config user.name "Test" &&
            chmod +x .git/hooks/post-checkout &&
            .git/hooks/post-checkout 2>&1 || true
            """,
            timeout=DOCKER_TIMEOUT,
        )

        assert clear_callbacks.wait_for_callback(
            "git-post-checkout-e2etest",
            timeout=5,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
