# tests/test_terminal.py
from io import StringIO
from rich.console import Console
from deep_lens.report.terminal import TerminalReporter
from deep_lens.models import AnalysisResult, StockInfo


def test_render_info():
    info = StockInfo(
        symbol="AAPL", name="Apple Inc.", sector="Technology",
        industry="Consumer Electronics", market_cap=3e12, current_price=195.0,
    )
    reporter = TerminalReporter()
    output = StringIO()
    console = Console(file=output, force_terminal=True)
    reporter.render_info(info, console=console)
    text = output.getvalue()
    assert "AAPL" in text
    assert "Apple" in text


def test_render_analysis():
    results = [
        AnalysisResult(
            symbol="AAPL", dimension="valuation", score=6.0,
            metrics={"pe_ratio": 30.0}, assessment="合理", details="PE: 30",
        ),
    ]
    reporter = TerminalReporter()
    output = StringIO()
    console = Console(file=output, force_terminal=True)
    reporter.render_analysis(results, overall_score=6.0, console=console)
    text = output.getvalue()
    assert "valuation" in text.lower() or "估值" in text
