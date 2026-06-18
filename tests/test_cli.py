from pathlib import Path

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


def test_run_command_creates_ingested_run(tmp_path: Path) -> None:
    input_path = tmp_path / "accounts.csv"
    input_path.write_text(
        "\n".join(
            [
                "name,domain,source_url,discovery_query",
                "Acme,acme.example,https://example.com/acme,query",
                "Acme Duplicate,www.acme.example,https://example.com/acme/jobs,query",
            ]
        )
    )
    icp_path = tmp_path / "icp.yaml"
    icp_path.write_text(
        "\n".join(
            [
                "name: test",
                "version: 0",
                "description: Test ICP",
                "criteria: []",
                "disqualifiers: []",
                "score:",
                "  qualification_threshold: 0",
            ]
        )
    )
    db_path = tmp_path / "gtm.db"
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "run",
            "--input",
            str(input_path),
            "--icp",
            str(icp_path),
            "--db",
            str(db_path),
        ],
    )

    assert result.exit_code == 0
    assert "Run created: run_" in result.output
    assert "Status: ingested" in result.output
    assert "Accounts ingested: 1" in result.output
    assert "Duplicates skipped: 1" in result.output
    assert db_path.exists()
