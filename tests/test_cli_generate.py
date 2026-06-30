from click.testing import CliRunner

from build_canary.cli import cli


def test_generate_rce_payload_with_concrete_command_without_beacon(tmp_path):
    output = tmp_path / "payload"
    runner = CliRunner()

    result = runner.invoke(
        cli,
        [
            "generate",
            "--id",
            "npm-preinstall",
            "--command",
            "echo demo-rce",
            "--output",
            str(output),
        ],
    )

    assert result.exit_code == 0, result.output
    assert "Custom command supplied; no beacon domain configured." in result.output
    package_json = output / "package.json"
    assert package_json.exists()
    assert "echo demo-rce" in package_json.read_text(encoding="utf-8")


def test_generate_requires_beacon_without_custom_command(tmp_path):
    runner = CliRunner()

    result = runner.invoke(
        cli,
        [
            "generate",
            "--id",
            "npm-preinstall",
            "--output",
            str(tmp_path / "payload"),
        ],
    )

    assert result.exit_code != 0
    assert "--beacon is required unless --command is supplied" in result.output
