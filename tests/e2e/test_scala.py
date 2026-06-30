"""
End-to-end tests for Scala/sbt payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def scala_image(docker_runner):
    """Build the Scala/sbt Docker image for tests."""
    return docker_runner.build_image("scala.Dockerfile")


class TestScalaSbtBuild:
    """Test sbt build.sbt payload."""

    @requires_docker
    def test_sbt_build_triggers_callback(
        self,
        scala_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """sbt compile should execute build.sbt and trigger callback."""
        gen_class = GeneratorRegistry.get("scala-sbt-build")
        assert gen_class is not None, "scala-sbt-build generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create project directory structure
        (payload_dir / "project").mkdir(exist_ok=True)
        (payload_dir / "project" / "build.properties").write_text("sbt.version=1.7.1\n")

        # Run sbt
        result = docker_runner.run_payload(
            scala_image,
            payload_dir,
            "sbt compile 2>&1 || true",
            timeout=180,  # sbt is slow on first run
        )

        assert clear_callbacks.wait_for_callback(
            "scala-sbt-build-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
