"""
End-to-end tests for .NET payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def dotnet_image(docker_runner):
    """Build the .NET Docker image for tests."""
    return docker_runner.build_image("dotnet.Dockerfile")


class TestDotnetBuildProps:
    """Test .NET Directory.Build.props payload."""

    @requires_docker
    def test_build_props_triggers_callback(
        self,
        dotnet_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """dotnet build should execute Directory.Build.props and trigger callback."""
        gen_class = GeneratorRegistry.get("dotnet-build-props")
        assert gen_class is not None, "dotnet-build-props generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create minimal csproj
        csproj = """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
  </PropertyGroup>
</Project>
"""
        (payload_dir / "Canary.csproj").write_text(csproj)

        # Run dotnet build
        result = docker_runner.run_payload(
            dotnet_image,
            payload_dir,
            "dotnet build 2>&1 || true",
            timeout=120,
        )

        assert clear_callbacks.wait_for_callback(
            "dotnet-build-props-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
