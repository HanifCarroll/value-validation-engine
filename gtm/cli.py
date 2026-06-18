from typing import Annotated

import typer

from gtm import __version__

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


def main() -> None:
    app()
