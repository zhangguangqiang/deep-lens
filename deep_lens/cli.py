import typer

app = typer.Typer(
    name="deep-lens",
    help="US stock fundamental analysis CLI tool.",
)


@app.callback()
def main() -> None:
    """US stock fundamental analysis CLI tool."""


@app.command()
def info(symbol: str) -> None:
    """Show basic company information."""
    typer.echo(f"Info for {symbol} - not yet implemented")


if __name__ == "__main__":
    app()
