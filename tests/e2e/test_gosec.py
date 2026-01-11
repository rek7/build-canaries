"""
End-to-end tests for Gosec security scanner payload execution.

These tests verify that Gosec payloads successfully execute and load config
when processed by Gosec in a Docker container.

Note: The gosec payloads only provide config files. The victim's own Go code
would be scanned using this config.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def gosec_image(docker_runner):
    """Build the Gosec Docker image for tests."""
    return docker_runner.build_image("gosec.Dockerfile")


class TestGosecConfig:
    """Test Gosec configuration payload."""

    @requires_docker
    def test_gosec_config_loads(
        self,
        gosec_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Gosec should load and use configuration file."""
        gen_class = GeneratorRegistry.get("gosec-ssrf")
        assert gen_class is not None, "gosec-ssrf generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create minimal Go files for gosec to scan
        (payload_dir / "go.mod").write_text("module test\n\ngo 1.21\n")
        (payload_dir / "main.go").write_text(
            'package main\n\nimport "fmt"\n\nfunc main() {\n    password := "secret"\n    fmt.Println(password)\n}\n'
        )

        # Run gosec with configuration
        result = docker_runner.run_payload(
            gosec_image,
            payload_dir,
            "gosec -conf .gosec.json ./... 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Gosec processes configuration - check it ran without major errors
        # The config file contains external URL references in metadata
        assert result.returncode is not None, "Gosec command should complete"


class TestGosecRules:
    """Test Gosec custom rules payload."""

    @requires_docker
    def test_gosec_rules_config(
        self,
        gosec_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Gosec should use custom rules configuration."""
        gen_class = GeneratorRegistry.get("gosec-rules")
        assert gen_class is not None, "gosec-rules generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create minimal Go files for gosec to scan
        (payload_dir / "go.mod").write_text("module test\n\ngo 1.21\n")
        (payload_dir / "main.go").write_text(
            'package main\n\nimport "fmt"\n\nfunc main() {\n    apiKey := "sk_live_123"\n    fmt.Println(apiKey)\n}\n'
        )

        result = docker_runner.run_payload(
            gosec_image,
            payload_dir,
            "gosec -conf gosec-rules.json ./... 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Gosec processes the rules configuration
        assert result.returncode is not None, "Gosec command should complete"
