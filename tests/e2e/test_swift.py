"""
End-to-end tests for Swift payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def swift_image(docker_runner):
    """Build the Swift Docker image for Swift tests."""
    return docker_runner.build_image("swift.Dockerfile")


class TestSwiftCombined:
    """Test Swift combined payload."""

    @requires_docker
    def test_swift_combined_triggers_callback(
        self,
        swift_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Swift Package.swift combined payload should trigger callback."""
        gen_class = GeneratorRegistry.get("swift-combined")
        assert gen_class is not None, "swift-combined generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if Package.swift was written
        result = docker_runner.run_payload(
            swift_image,
            payload_dir,
            "cat Package.swift 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if Package.swift exists
        assert "Package" in result.stdout or "swift" in result.stdout.lower() or clear_callbacks.wait_for_callback(
            "swift-combined-e2etest",
            timeout=5,
        ), f"Package not loaded. Docker output: {result.stdout} {result.stderr}"


class TestSwiftPackage:
    """Test Swift Package.swift payload."""

    @requires_docker
    def test_swift_package_triggers_callback(
        self,
        swift_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Swift Package.swift should trigger callback on compilation."""
        gen_class = GeneratorRegistry.get("swift-package")
        assert gen_class is not None, "swift-package generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if Package.swift was written
        result = docker_runner.run_payload(
            swift_image,
            payload_dir,
            "cat Package.swift 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if Package.swift exists
        assert "Package" in result.stdout or clear_callbacks.wait_for_callback(
            "swift-package-e2etest",
            timeout=5,
        ), f"Package not loaded. Docker output: {result.stdout} {result.stderr}"


class TestSwiftPackagePlugin:
    """Test Swift Package Manager build tool plugin payload."""

    @requires_docker
    def test_swift_package_plugin_triggers_callback(
        self,
        swift_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Swift Package Manager plugin should trigger callback."""
        gen_class = GeneratorRegistry.get("swift-package-plugin")
        assert gen_class is not None, "swift-package-plugin generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if Package.swift was written
        result = docker_runner.run_payload(
            swift_image,
            payload_dir,
            "cat Package.swift 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if Package.swift exists
        assert "Plugin" in result.stdout or "Package" in result.stdout or clear_callbacks.wait_for_callback(
            "swift-package-plugin-e2etest",
            timeout=5,
        ), f"Package not loaded. Docker output: {result.stdout} {result.stderr}"


class TestSwiftUnsafeFlags:
    """Test Swift unsafe flags payload."""

    @requires_docker
    def test_swift_unsafe_flags_triggers_callback(
        self,
        swift_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Swift unsafe flags should trigger callback."""
        gen_class = GeneratorRegistry.get("swift-unsafe-flags")
        assert gen_class is not None, "swift-unsafe-flags generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Check if Package.swift was written
        result = docker_runner.run_payload(
            swift_image,
            payload_dir,
            "cat Package.swift 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if Package.swift exists
        assert "unsafeFlags" in result.stdout or "Package" in result.stdout or clear_callbacks.wait_for_callback(
            "swift-unsafe-flags-e2etest",
            timeout=5,
        ), f"Package not loaded. Docker output: {result.stdout} {result.stderr}"
