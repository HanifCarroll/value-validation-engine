from typer.testing import CliRunner

from gtm import __version__
from gtm.cli import app


def test_cli_help_smoke() -> None:
    runner = CliRunner()

    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "Value Validation Engine" in result.output


def test_cli_version_smoke() -> None:
    runner = CliRunner()

    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert f"gtm {__version__}" in result.output
