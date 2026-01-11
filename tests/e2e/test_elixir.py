"""
End-to-end tests for Elixir/Mix payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def elixir_image(docker_runner):
    """Build the Elixir Docker image for tests."""
    return docker_runner.build_image("elixir.Dockerfile")


class TestElixirMixExs:
    """Test Elixir mix.exs payload."""

    @requires_docker
    def test_mix_exs_triggers_callback(
        self,
        elixir_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """mix compile should execute mix.exs and trigger callback."""
        gen_class = GeneratorRegistry.get("elixir-mix-exs")
        assert gen_class is not None, "elixir-mix-exs generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Run mix compile
        result = docker_runner.run_payload(
            elixir_image,
            payload_dir,
            "mix local.hex --force && mix compile 2>&1 || true",
            timeout=120,
        )

        assert clear_callbacks.wait_for_callback(
            "elixir-mix-exs-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"


class TestElixirConfig:
    """Test Elixir config.exs payload."""

    @requires_docker
    def test_config_triggers_callback(
        self,
        elixir_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """mix compile should execute config.exs and trigger callback."""
        gen_class = GeneratorRegistry.get("elixir-config")
        assert gen_class is not None, "elixir-config generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create minimal mix.exs
        mix_exs = """
defmodule Canary.MixProject do
  use Mix.Project
  def project do
    [app: :canary, version: "0.1.0", elixir: "~> 1.14"]
  end
end
"""
        (payload_dir / "mix.exs").write_text(mix_exs)

        # Run mix compile
        result = docker_runner.run_payload(
            elixir_image,
            payload_dir,
            "mix local.hex --force && mix compile 2>&1 || true",
            timeout=120,
        )

        assert clear_callbacks.wait_for_callback(
            "elixir-config-e2etest",
            timeout=10,
        ), f"Expected callback not received. Docker output: {result.stdout} {result.stderr}"
