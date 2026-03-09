"""CLI entry point for Deep Lens."""

from __future__ import annotations

from typing import List, Optional

import typer

from deep_lens.analysis.comparator import PeerComparator
from deep_lens.analysis.growth import GrowthAnalyzer
from deep_lens.analysis.health import HealthAnalyzer
from deep_lens.analysis.profitability import ProfitabilityAnalyzer
from deep_lens.analysis.valuation import ValuationAnalyzer
from deep_lens.data.fetcher import StockFetcher
from deep_lens.models import AnalysisResult
from deep_lens.report.export import CsvExporter
from deep_lens.report.terminal import TerminalReporter

app = typer.Typer(
    name="deep-lens",
    help="US stock fundamental analysis CLI tool.",
)

fetcher = StockFetcher()
reporter = TerminalReporter()


def _run_all_analysis(symbol: str):
    """Run all analysis dimensions and return results + overall score."""
    info = fetcher.get_info(symbol)
    financials = fetcher.get_financials(symbol)

    results = [
        ValuationAnalyzer().analyze(info, financials),
        ProfitabilityAnalyzer().analyze(financials),
        GrowthAnalyzer().analyze(financials),
        HealthAnalyzer().analyze(financials),
    ]

    comparator = PeerComparator()
    table = comparator.compare({symbol: results})
    overall = table[symbol]["overall_score"] or 0.0

    return results, overall


@app.command()
def info(symbol: str) -> None:
    """Show basic company information."""
    stock_info = fetcher.get_info(symbol.upper())
    reporter.render_info(stock_info)


@app.command()
def financials(symbol: str) -> None:
    """Show financial statements summary."""
    from rich.console import Console
    console = Console()
    data = fetcher.get_financials(symbol.upper())
    console.print(f"\n[bold cyan]{symbol.upper()} - Income Statement[/bold cyan]")
    console.print(data.income_statement.to_string())
    console.print(f"\n[bold cyan]{symbol.upper()} - Balance Sheet[/bold cyan]")
    console.print(data.balance_sheet.to_string())
    console.print(f"\n[bold cyan]{symbol.upper()} - Cash Flow[/bold cyan]")
    console.print(data.cash_flow.to_string())


@app.command()
def valuation(symbol: str) -> None:
    """Run valuation analysis."""
    symbol = symbol.upper()
    stock_info = fetcher.get_info(symbol)
    financial_data = fetcher.get_financials(symbol)
    result = ValuationAnalyzer().analyze(stock_info, financial_data)
    reporter.render_analysis([result], overall_score=result.score)


@app.command()
def report(
    symbol: str,
    export: Optional[str] = typer.Option(None, "--export", "-e", help="Export to CSV file path"),
) -> None:
    """Generate full fundamental analysis report."""
    symbol = symbol.upper()
    results, overall = _run_all_analysis(symbol)

    stock_info = fetcher.get_info(symbol)
    reporter.render_info(stock_info)
    reporter.render_analysis(results, overall_score=overall)

    if export:
        path = CsvExporter().export(results, overall_score=overall, path=export)
        typer.echo(f"\nExported to {path}")


@app.command()
def compare(symbols: List[str]) -> None:
    """Compare multiple stocks side by side."""
    all_results = {}
    for s in symbols:
        s = s.upper()
        results, _ = _run_all_analysis(s)
        all_results[s] = results

    comparator = PeerComparator()
    table_data = comparator.compare(all_results)
    reporter.render_comparison(table_data)


if __name__ == "__main__":
    app()
