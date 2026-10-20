"""Typer entry point for reporting commands."""

import typer

app = typer.Typer(no_args_is_help=True)


@app.command()
def version() -> None:
    """Print the CLI version."""
    typer.echo("automation-model-evaluation 0.1.0")


def main() -> None:
    """Run the reporting CLI."""
    app()
