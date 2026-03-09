# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Deep Lens is a US stock fundamental analysis CLI tool. It fetches data from yfinance, runs multi-dimensional fundamental analysis, and outputs results to terminal (rich tables) or CSV. Assessment labels are in Chinese.

## Commands

```bash
# Install (editable, with dev deps)
pip install -e ".[dev]"

# Run all tests
python3 -m pytest -v

# Run a single test file
python3 -m pytest tests/test_valuation.py -v

# Run a specific test
python3 -m pytest tests/test_valuation.py::test_valuation_pe_ratio -v

# CLI usage
deep-lens info AAPL
deep-lens report AAPL
deep-lens report AAPL --export report.csv
deep-lens compare AAPL MSFT GOOGL
```

## Architecture

**Data flow:** CLI (typer) → StockFetcher (yfinance) → Analysis modules → Report output

Three layers, each independent and testable:

- **`data/`** — `StockFetcher` wraps yfinance; `Cache` provides SQLite key-value store with 24h TTL
- **`analysis/`** — Four independent analyzers (`ValuationAnalyzer`, `ProfitabilityAnalyzer`, `GrowthAnalyzer`, `HealthAnalyzer`) each return an `AnalysisResult` with a 1-10 score. `PeerComparator` aggregates scores with weights: growth 30%, valuation 25%, profitability 25%, health 20%
- **`report/`** — `TerminalReporter` renders rich tables (testable via `Console(file=StringIO)`); `CsvExporter` writes CSV

**Core models** in `models.py`: `StockInfo`, `FinancialData` (holds pandas DataFrames), `AnalysisResult` (score + metrics + assessment). All are Pydantic models with `arbitrary_types_allowed=True`.

**CLI wiring** in `cli.py`: `_run_all_analysis(symbol)` orchestrates all four analyzers and computes overall score via `PeerComparator`. Five commands: `info`, `financials`, `valuation`, `report`, `compare`.

## Key Conventions

- **Python 3.9+** — use `from typing import Dict, List, Optional` instead of `dict[str, X]` / `list[str]` / `X | None`
- **Testing** — mock yfinance with `@patch("deep_lens.data.fetcher.yf.Ticker")`; use `_make_info()` / `_make_financials()` factory helpers to build test data; use `typer.testing.CliRunner` for CLI integration tests
- **Analyzer pattern** — each analyzer has `analyze()` returning `AnalysisResult`, `_get_latest()` to extract most recent value from DataFrame row, `_score()` with threshold-based scoring, `_assess()` mapping score to Chinese label
