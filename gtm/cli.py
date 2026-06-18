from pathlib import Path
from typing import Annotated

import typer

from gtm import __version__
from gtm.infra.db import DEFAULT_DB_PATH
from gtm.pipeline import start_account_run

app = typer.Typer(
    name="gtm",
    help="Value Validation Engine.",
    no_args_is_help=True,
)


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"gtm {__version__}")
        raise typer.Exit()


@app.callback()
def callback(
    version: Annotated[
        bool | None,
        typer.Option(
            "--version",
            callback=_version_callback,
            help="Show the CLI version.",
            is_eager=True,
        ),
    ] = None,
) -> None:
    """Value Validation Engine CLI."""


@app.command("run")
def run_command(
    input_file: Annotated[
        Path,
        typer.Option(
            "--input",
            exists=True,
            file_okay=True,
            dir_okay=False,
            readable=True,
            help="CSV file of account candidates.",
        ),
    ],
    icp_path: Annotated[
        Path,
        typer.Option(
            "--icp",
            exists=True,
            file_okay=True,
            dir_okay=False,
            readable=True,
            help="ICP configuration YAML.",
        ),
    ],
    db_path: Annotated[
        Path,
        typer.Option(
            "--db",
            help="SQLite database path for local run state.",
        ),
    ] = DEFAULT_DB_PATH,
) -> None:
    """Start an account run from CSV input."""
    try:
        summary = start_account_run(
            input_path=input_file,
            icp_path=icp_path,
            db_path=db_path,
        )
    except ValueError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    typer.echo(f"Run created: {summary.run_id}")
    typer.echo(f"Status: {summary.status}")
    typer.echo(f"Accounts ingested: {summary.account_count}")
    typer.echo(f"Duplicates skipped: {summary.duplicate_count}")
    typer.echo(f"Database: {summary.db_path}")


def main() -> None:
    app()
