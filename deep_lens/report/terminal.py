"""Rich terminal report output."""

from __future__ import annotations

from rich.console import Console
from rich.table import Table

from deep_lens.models import AnalysisResult, StockInfo


class TerminalReporter:
    def render_info(self, info, console=None):
        console = console or Console()
        table = Table(title=f"{info.symbol} - {info.name}")
        table.add_column("Field", style="cyan")
        table.add_column("Value", style="green")
        table.add_row("Sector", info.sector)
        table.add_row("Industry", info.industry)
        table.add_row("Market Cap", f"${info.market_cap:,.0f}")
        table.add_row("Price", f"${info.current_price:,.2f}")
        console.print(table)

    def render_analysis(self, results, overall_score, console=None):
        console = console or Console()
        table = Table(title="Fundamental Analysis")
        table.add_column("Dimension", style="cyan")
        table.add_column("Score", justify="right", style="green")
        table.add_column("Assessment", style="yellow")
        table.add_column("Details")
        for r in results:
            table.add_row(r.dimension, f"{r.score:.1f}/10", r.assessment, r.details)
        console.print(table)
        color = "green" if overall_score >= 7 else "yellow" if overall_score >= 5 else "red"
        console.print(f"\n[bold {color}]Overall Score: {overall_score:.1f} / 10[/bold {color}]")

    def render_comparison(self, table_data, console=None):
        console = console or Console()
        if not table_data:
            console.print("[yellow]No data to compare.[/yellow]")
            return
        table = Table(title="Peer Comparison")
        table.add_column("Symbol", style="cyan")
        first = next(iter(table_data.values()))
        dims = [k for k in first if k != "overall_score"]
        for d in dims:
            table.add_column(d.capitalize(), justify="right")
        table.add_column("Overall", justify="right", style="bold green")
        for symbol, scores in table_data.items():
            row = [symbol]
            for d in dims:
                val = scores.get(d)
                row.append(f"{val:.1f}" if val is not None else "-")
            overall = scores.get("overall_score")
            row.append(f"{overall:.1f}" if overall is not None else "-")
            table.add_row(*row)
        console.print(table)
