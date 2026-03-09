# Deep Lens Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a CLI tool for US stock fundamental analysis with scoring, using Python + yfinance.

**Architecture:** Modular CLI with data layer (yfinance + SQLite cache), analysis engine (valuation, profitability, growth, health, comparator), and report output (rich terminal + CSV export). Each layer is independent and testable.

**Tech Stack:** Python 3.11+, yfinance, pandas, typer, rich, pydantic, sqlite3, pytest

---

### Task 1: Project Scaffolding

**Files:**
- Create: `pyproject.toml`
- Create: `deep_lens/__init__.py`
- Create: `deep_lens/cli.py`
- Create: `tests/__init__.py`
- Create: `tests/test_cli.py`

**Step 1: Create pyproject.toml**

```toml
[build-system]
requires = ["setuptools>=68.0", "wheel"]
build-backend = "setuptools.backends._legacy:_Backend"

[project]
name = "deep-lens"
version = "0.1.0"
description = "US stock fundamental analysis CLI tool"
requires-python = ">=3.11"
dependencies = [
    "yfinance>=0.2.36",
    "pandas>=2.0",
    "typer>=0.9",
    "rich>=13.0",
    "pydantic>=2.0",
]

[project.scripts]
deep-lens = "deep_lens.cli:app"

[tool.pytest.ini_options]
testpaths = ["tests"]

[project.optional-dependencies]
dev = ["pytest>=7.0", "pytest-cov"]
```

**Step 2: Create deep_lens/__init__.py**

```python
"""Deep Lens - US stock fundamental analysis CLI tool."""
```

**Step 3: Create minimal CLI entry point**

```python
# deep_lens/cli.py
import typer

app = typer.Typer(
    name="deep-lens",
    help="US stock fundamental analysis CLI tool.",
)


@app.command()
def info(symbol: str) -> None:
    """Show basic company information."""
    typer.echo(f"Info for {symbol} - not yet implemented")


if __name__ == "__main__":
    app()
```

**Step 4: Write the failing test**

```python
# tests/__init__.py
# (empty)

# tests/test_cli.py
from typer.testing import CliRunner
from deep_lens.cli import app

runner = CliRunner()


def test_info_command_exists():
    result = runner.invoke(app, ["info", "AAPL"])
    assert result.exit_code == 0
    assert "AAPL" in result.stdout
```

**Step 5: Install dependencies and run test**

Run: `pip install -e ".[dev]" && pytest tests/test_cli.py -v`
Expected: PASS

**Step 6: Commit**

```bash
git add pyproject.toml deep_lens/ tests/
git commit -m "feat: project scaffolding with CLI entry point"
```

---

### Task 2: Data Models

**Files:**
- Create: `deep_lens/models.py`
- Create: `tests/test_models.py`

**Step 1: Write the failing test**

```python
# tests/test_models.py
from deep_lens.models import StockInfo, FinancialData, AnalysisResult


def test_stock_info_creation():
    info = StockInfo(
        symbol="AAPL",
        name="Apple Inc.",
        sector="Technology",
        industry="Consumer Electronics",
        market_cap=3_000_000_000_000,
        current_price=195.0,
        currency="USD",
    )
    assert info.symbol == "AAPL"
    assert info.market_cap == 3_000_000_000_000


def test_financial_data_creation():
    import pandas as pd

    data = FinancialData(
        symbol="AAPL",
        income_statement=pd.DataFrame({"revenue": [100, 200]}),
        balance_sheet=pd.DataFrame({"total_assets": [500, 600]}),
        cash_flow=pd.DataFrame({"free_cash_flow": [50, 60]}),
    )
    assert data.symbol == "AAPL"
    assert len(data.income_statement) == 2


def test_analysis_result_creation():
    result = AnalysisResult(
        symbol="AAPL",
        dimension="valuation",
        score=7.5,
        max_score=10.0,
        metrics={"pe_ratio": 28.5, "pb_ratio": 45.0},
        assessment="合理",
        details="PE ratio is within historical average range.",
    )
    assert result.score == 7.5
    assert result.dimension == "valuation"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_models.py -v`
Expected: FAIL with ImportError

**Step 3: Write implementation**

```python
# deep_lens/models.py
"""Data models for Deep Lens."""

from __future__ import annotations

import pandas as pd
from pydantic import BaseModel, ConfigDict


class StockInfo(BaseModel):
    """Basic company information."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    symbol: str
    name: str
    sector: str
    industry: str
    market_cap: float
    current_price: float
    currency: str = "USD"


class FinancialData(BaseModel):
    """Financial statements data."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    symbol: str
    income_statement: pd.DataFrame
    balance_sheet: pd.DataFrame
    cash_flow: pd.DataFrame


class AnalysisResult(BaseModel):
    """Result of a single analysis dimension."""

    symbol: str
    dimension: str
    score: float
    max_score: float = 10.0
    metrics: dict[str, float | None]
    assessment: str
    details: str
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_models.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add deep_lens/models.py tests/test_models.py
git commit -m "feat: add pydantic data models"
```

---

### Task 3: Data Fetcher (yfinance wrapper)

**Files:**
- Create: `deep_lens/data/__init__.py`
- Create: `deep_lens/data/fetcher.py`
- Create: `tests/test_fetcher.py`

**Step 1: Write the failing test**

Note: Tests mock yfinance to avoid network calls.

```python
# tests/test_fetcher.py
from unittest.mock import MagicMock, patch
import pandas as pd
from deep_lens.data.fetcher import StockFetcher


@patch("deep_lens.data.fetcher.yf.Ticker")
def test_fetch_info(mock_ticker_cls):
    mock_ticker = MagicMock()
    mock_ticker.info = {
        "symbol": "AAPL",
        "longName": "Apple Inc.",
        "sector": "Technology",
        "industry": "Consumer Electronics",
        "marketCap": 3_000_000_000_000,
        "currentPrice": 195.0,
        "currency": "USD",
    }
    mock_ticker_cls.return_value = mock_ticker

    fetcher = StockFetcher()
    info = fetcher.get_info("AAPL")

    assert info.symbol == "AAPL"
    assert info.name == "Apple Inc."
    assert info.market_cap == 3_000_000_000_000


@patch("deep_lens.data.fetcher.yf.Ticker")
def test_fetch_financials(mock_ticker_cls):
    mock_ticker = MagicMock()
    mock_ticker.income_stmt = pd.DataFrame({"col": [1, 2]})
    mock_ticker.balance_sheet = pd.DataFrame({"col": [3, 4]})
    mock_ticker.cash_flow = pd.DataFrame({"col": [5, 6]})
    mock_ticker_cls.return_value = mock_ticker

    fetcher = StockFetcher()
    data = fetcher.get_financials("AAPL")

    assert data.symbol == "AAPL"
    assert len(data.income_statement) == 2
    assert len(data.balance_sheet) == 2
    assert len(data.cash_flow) == 2
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_fetcher.py -v`
Expected: FAIL with ImportError

**Step 3: Write implementation**

```python
# deep_lens/data/__init__.py
"""Data fetching and caching layer."""

# deep_lens/data/fetcher.py
"""yfinance data fetcher."""

from __future__ import annotations

import yfinance as yf

from deep_lens.models import FinancialData, StockInfo


class StockFetcher:
    """Fetches stock data from yfinance."""

    def get_info(self, symbol: str) -> StockInfo:
        """Fetch basic company information."""
        ticker = yf.Ticker(symbol)
        info = ticker.info
        return StockInfo(
            symbol=info.get("symbol", symbol),
            name=info.get("longName", ""),
            sector=info.get("sector", ""),
            industry=info.get("industry", ""),
            market_cap=info.get("marketCap", 0),
            current_price=info.get("currentPrice", 0),
            currency=info.get("currency", "USD"),
        )

    def get_financials(self, symbol: str) -> FinancialData:
        """Fetch financial statements."""
        ticker = yf.Ticker(symbol)
        return FinancialData(
            symbol=symbol,
            income_statement=ticker.income_stmt,
            balance_sheet=ticker.balance_sheet,
            cash_flow=ticker.cash_flow,
        )
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_fetcher.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add deep_lens/data/ tests/test_fetcher.py
git commit -m "feat: add yfinance data fetcher"
```

---

### Task 4: SQLite Cache

**Files:**
- Create: `deep_lens/data/cache.py`
- Create: `tests/test_cache.py`

**Step 1: Write the failing test**

```python
# tests/test_cache.py
import json
import time
from deep_lens.data.cache import Cache


def test_cache_set_and_get(tmp_path):
    cache = Cache(db_path=tmp_path / "test.db")
    cache.set("AAPL:info", {"name": "Apple"})
    result = cache.get("AAPL:info")
    assert result == {"name": "Apple"}


def test_cache_miss(tmp_path):
    cache = Cache(db_path=tmp_path / "test.db")
    result = cache.get("MISSING")
    assert result is None


def test_cache_expiry(tmp_path):
    cache = Cache(db_path=tmp_path / "test.db", ttl_seconds=1)
    cache.set("AAPL:info", {"name": "Apple"})
    time.sleep(1.1)
    result = cache.get("AAPL:info")
    assert result is None
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_cache.py -v`
Expected: FAIL with ImportError

**Step 3: Write implementation**

```python
# deep_lens/data/cache.py
"""SQLite-based caching layer."""

from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path


class Cache:
    """Simple key-value cache backed by SQLite."""

    def __init__(
        self,
        db_path: str | Path = "data/cache.db",
        ttl_seconds: int = 86400,  # 24 hours
    ) -> None:
        self.db_path = Path(db_path)
        self.ttl_seconds = ttl_seconds
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS cache (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    created_at REAL NOT NULL
                )
                """
            )

    def get(self, key: str) -> dict | None:
        """Get value from cache. Returns None if missing or expired."""
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT value, created_at FROM cache WHERE key = ?", (key,)
            ).fetchone()
        if row is None:
            return None
        value, created_at = row
        if time.time() - created_at > self.ttl_seconds:
            self.delete(key)
            return None
        return json.loads(value)

    def set(self, key: str, value: dict) -> None:
        """Set value in cache."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO cache (key, value, created_at) VALUES (?, ?, ?)",
                (key, json.dumps(value), time.time()),
            )

    def delete(self, key: str) -> None:
        """Delete a key from cache."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM cache WHERE key = ?", (key,))
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_cache.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add deep_lens/data/cache.py tests/test_cache.py
git commit -m "feat: add SQLite cache layer"
```

---

### Task 5: Valuation Analysis

**Files:**
- Create: `deep_lens/analysis/__init__.py`
- Create: `deep_lens/analysis/valuation.py`
- Create: `tests/test_valuation.py`

**Step 1: Write the failing test**

```python
# tests/test_valuation.py
import pandas as pd
from deep_lens.analysis.valuation import ValuationAnalyzer
from deep_lens.models import FinancialData, StockInfo


def _make_info(**overrides) -> StockInfo:
    defaults = dict(
        symbol="AAPL", name="Apple", sector="Tech", industry="CE",
        market_cap=3e12, current_price=195.0,
    )
    defaults.update(overrides)
    return StockInfo(**defaults)


def _make_financials() -> FinancialData:
    years = pd.to_datetime(["2024", "2023", "2022", "2021", "2020"])
    income = pd.DataFrame(
        {"TotalRevenue": [380e9, 360e9, 390e9, 365e9, 275e9],
         "NetIncome": [95e9, 90e9, 100e9, 95e9, 57e9]},
        index=years,
    ).T
    balance = pd.DataFrame(
        {"TotalAssets": [350e9, 340e9, 350e9, 350e9, 320e9],
         "StockholdersEquity": [62e9, 60e9, 50e9, 63e9, 65e9],
         "TotalDebt": [110e9, 111e9, 120e9, 125e9, 112e9]},
        index=years,
    ).T
    cash_flow = pd.DataFrame(
        {"FreeCashFlow": [110e9, 100e9, 111e9, 93e9, 73e9]},
        index=years,
    ).T
    return FinancialData(
        symbol="AAPL", income_statement=income,
        balance_sheet=balance, cash_flow=cash_flow,
    )


def test_valuation_analysis_returns_result():
    analyzer = ValuationAnalyzer()
    result = analyzer.analyze(_make_info(), _make_financials())
    assert result.dimension == "valuation"
    assert 1 <= result.score <= 10
    assert "pe_ratio" in result.metrics
    assert result.assessment in ("低估", "合理", "高估")


def test_valuation_pe_ratio():
    analyzer = ValuationAnalyzer()
    info = _make_info(market_cap=3e12, current_price=195.0)
    financials = _make_financials()
    result = analyzer.analyze(info, financials)
    # PE = market_cap / net_income = 3e12 / 95e9 ≈ 31.6
    assert result.metrics["pe_ratio"] is not None
    assert 25 < result.metrics["pe_ratio"] < 40
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_valuation.py -v`
Expected: FAIL with ImportError

**Step 3: Write implementation**

```python
# deep_lens/analysis/__init__.py
"""Analysis engine modules."""

# deep_lens/analysis/valuation.py
"""Valuation analysis: PE, PB, PS, EV/EBITDA."""

from __future__ import annotations

from deep_lens.models import AnalysisResult, FinancialData, StockInfo


class ValuationAnalyzer:
    """Analyze stock valuation multiples."""

    def analyze(self, info: StockInfo, financials: FinancialData) -> AnalysisResult:
        income = financials.income_statement
        balance = financials.balance_sheet

        # Latest year is first column
        net_income = self._get_latest(income, "NetIncome")
        revenue = self._get_latest(income, "TotalRevenue")
        equity = self._get_latest(balance, "StockholdersEquity")

        pe = info.market_cap / net_income if net_income and net_income > 0 else None
        pb = info.market_cap / equity if equity and equity > 0 else None
        ps = info.market_cap / revenue if revenue and revenue > 0 else None

        metrics = {"pe_ratio": pe, "pb_ratio": pb, "ps_ratio": ps}
        score = self._score(metrics)
        assessment = self._assess(score)

        return AnalysisResult(
            symbol=info.symbol,
            dimension="valuation",
            score=score,
            metrics=metrics,
            assessment=assessment,
            details=self._build_details(metrics, assessment),
        )

    def _get_latest(self, df, row_name: str) -> float | None:
        if row_name in df.index:
            val = df.loc[row_name].iloc[0]
            if val is not None:
                return float(val)
        return None

    def _score(self, metrics: dict) -> float:
        """Score 1-10 based on valuation multiples. Lower = cheaper = higher score."""
        pe = metrics.get("pe_ratio")
        if pe is None:
            return 5.0
        if pe < 10:
            return 9.0
        if pe < 15:
            return 8.0
        if pe < 20:
            return 7.0
        if pe < 25:
            return 6.0
        if pe < 30:
            return 5.0
        if pe < 40:
            return 4.0
        if pe < 60:
            return 3.0
        return 2.0

    def _assess(self, score: float) -> str:
        if score >= 7:
            return "低估"
        if score >= 4:
            return "合理"
        return "高估"

    def _build_details(self, metrics: dict, assessment: str) -> str:
        parts = []
        for name, val in metrics.items():
            if val is not None:
                parts.append(f"{name}: {val:.2f}")
        return f"Valuation is {assessment}. " + ", ".join(parts)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_valuation.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add deep_lens/analysis/ tests/test_valuation.py
git commit -m "feat: add valuation analysis module"
```

---

### Task 6: Profitability Analysis

**Files:**
- Create: `deep_lens/analysis/profitability.py`
- Create: `tests/test_profitability.py`

**Step 1: Write the failing test**

```python
# tests/test_profitability.py
import pandas as pd
from deep_lens.analysis.profitability import ProfitabilityAnalyzer
from deep_lens.models import FinancialData


def _make_financials() -> FinancialData:
    years = pd.to_datetime(["2024", "2023", "2022", "2021"])
    income = pd.DataFrame(
        {"TotalRevenue": [380e9, 360e9, 390e9, 365e9],
         "NetIncome": [95e9, 90e9, 100e9, 95e9],
         "GrossProfit": [170e9, 165e9, 170e9, 150e9]},
        index=years,
    ).T
    balance = pd.DataFrame(
        {"TotalAssets": [350e9, 340e9, 350e9, 350e9],
         "StockholdersEquity": [62e9, 60e9, 50e9, 63e9]},
        index=years,
    ).T
    cash_flow = pd.DataFrame(
        {"FreeCashFlow": [110e9, 100e9, 111e9, 93e9]},
        index=years,
    ).T
    return FinancialData(
        symbol="AAPL", income_statement=income,
        balance_sheet=balance, cash_flow=cash_flow,
    )


def test_profitability_returns_result():
    analyzer = ProfitabilityAnalyzer()
    result = analyzer.analyze(_make_financials())
    assert result.dimension == "profitability"
    assert 1 <= result.score <= 10
    assert "roe" in result.metrics
    assert "net_margin" in result.metrics


def test_profitability_roe():
    analyzer = ProfitabilityAnalyzer()
    result = analyzer.analyze(_make_financials())
    # ROE = net_income / equity = 95e9 / 62e9 ≈ 1.53 = 153%
    assert result.metrics["roe"] is not None
    assert result.metrics["roe"] > 1.0
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_profitability.py -v`
Expected: FAIL with ImportError

**Step 3: Write implementation**

```python
# deep_lens/analysis/profitability.py
"""Profitability analysis: ROE, ROA, net margin, gross margin."""

from __future__ import annotations

from deep_lens.models import AnalysisResult, FinancialData


class ProfitabilityAnalyzer:
    """Analyze profitability metrics and trends."""

    def analyze(self, financials: FinancialData) -> AnalysisResult:
        income = financials.income_statement
        balance = financials.balance_sheet

        net_income = self._get_latest(income, "NetIncome")
        revenue = self._get_latest(income, "TotalRevenue")
        gross_profit = self._get_latest(income, "GrossProfit")
        total_assets = self._get_latest(balance, "TotalAssets")
        equity = self._get_latest(balance, "StockholdersEquity")

        roe = net_income / equity if net_income and equity and equity != 0 else None
        roa = net_income / total_assets if net_income and total_assets and total_assets != 0 else None
        net_margin = net_income / revenue if net_income and revenue and revenue != 0 else None
        gross_margin = gross_profit / revenue if gross_profit and revenue and revenue != 0 else None

        metrics = {
            "roe": roe,
            "roa": roa,
            "net_margin": net_margin,
            "gross_margin": gross_margin,
        }

        score = self._score(metrics)

        return AnalysisResult(
            symbol=financials.symbol,
            dimension="profitability",
            score=score,
            metrics=metrics,
            assessment=self._assess(score),
            details=self._build_details(metrics),
        )

    def _get_latest(self, df, row_name: str) -> float | None:
        if row_name in df.index:
            val = df.loc[row_name].iloc[0]
            if val is not None:
                return float(val)
        return None

    def _score(self, metrics: dict) -> float:
        scores = []
        roe = metrics.get("roe")
        if roe is not None:
            if roe > 0.25:
                scores.append(9)
            elif roe > 0.15:
                scores.append(7)
            elif roe > 0.10:
                scores.append(5)
            else:
                scores.append(3)

        net_margin = metrics.get("net_margin")
        if net_margin is not None:
            if net_margin > 0.20:
                scores.append(9)
            elif net_margin > 0.10:
                scores.append(7)
            elif net_margin > 0.05:
                scores.append(5)
            else:
                scores.append(3)

        return sum(scores) / len(scores) if scores else 5.0

    def _assess(self, score: float) -> str:
        if score >= 7:
            return "优秀"
        if score >= 5:
            return "良好"
        return "一般"

    def _build_details(self, metrics: dict) -> str:
        parts = []
        for name, val in metrics.items():
            if val is not None:
                parts.append(f"{name}: {val:.2%}")
        return ", ".join(parts)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_profitability.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add deep_lens/analysis/profitability.py tests/test_profitability.py
git commit -m "feat: add profitability analysis module"
```

---

### Task 7: Growth Analysis

**Files:**
- Create: `deep_lens/analysis/growth.py`
- Create: `tests/test_growth.py`

**Step 1: Write the failing test**

```python
# tests/test_growth.py
import pandas as pd
from deep_lens.analysis.growth import GrowthAnalyzer
from deep_lens.models import FinancialData


def _make_financials() -> FinancialData:
    years = pd.to_datetime(["2024", "2023", "2022", "2021"])
    income = pd.DataFrame(
        {"TotalRevenue": [400e9, 360e9, 320e9, 280e9],
         "NetIncome": [100e9, 85e9, 75e9, 60e9]},
        index=years,
    ).T
    balance = pd.DataFrame({"TotalAssets": [350e9] * 4}, index=years).T
    cash_flow = pd.DataFrame({"FreeCashFlow": [110e9] * 4}, index=years).T
    return FinancialData(
        symbol="AAPL", income_statement=income,
        balance_sheet=balance, cash_flow=cash_flow,
    )


def test_growth_returns_result():
    analyzer = GrowthAnalyzer()
    result = analyzer.analyze(_make_financials())
    assert result.dimension == "growth"
    assert 1 <= result.score <= 10
    assert "revenue_yoy" in result.metrics
    assert "net_income_yoy" in result.metrics


def test_growth_revenue_yoy():
    analyzer = GrowthAnalyzer()
    result = analyzer.analyze(_make_financials())
    # Revenue YoY = (400 - 360) / 360 ≈ 11.1%
    assert result.metrics["revenue_yoy"] is not None
    assert 0.10 < result.metrics["revenue_yoy"] < 0.13


def test_growth_cagr():
    analyzer = GrowthAnalyzer()
    result = analyzer.analyze(_make_financials())
    # Revenue CAGR over 3 years: (400/280)^(1/3) - 1 ≈ 12.6%
    assert "revenue_cagr" in result.metrics
    assert result.metrics["revenue_cagr"] is not None
    assert 0.10 < result.metrics["revenue_cagr"] < 0.15
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_growth.py -v`
Expected: FAIL with ImportError

**Step 3: Write implementation**

```python
# deep_lens/analysis/growth.py
"""Growth analysis: revenue/income YoY growth, CAGR."""

from __future__ import annotations

from deep_lens.models import AnalysisResult, FinancialData


class GrowthAnalyzer:
    """Analyze growth metrics and trends."""

    def analyze(self, financials: FinancialData) -> AnalysisResult:
        income = financials.income_statement

        revenue_yoy = self._yoy(income, "TotalRevenue")
        net_income_yoy = self._yoy(income, "NetIncome")
        revenue_cagr = self._cagr(income, "TotalRevenue")

        metrics = {
            "revenue_yoy": revenue_yoy,
            "net_income_yoy": net_income_yoy,
            "revenue_cagr": revenue_cagr,
        }
        score = self._score(metrics)

        return AnalysisResult(
            symbol=financials.symbol,
            dimension="growth",
            score=score,
            metrics=metrics,
            assessment=self._assess(score),
            details=self._build_details(metrics),
        )

    def _get_row_values(self, df, row_name: str) -> list[float]:
        """Get row values as a list (columns are years, latest first)."""
        if row_name not in df.index:
            return []
        return [float(v) for v in df.loc[row_name].values if v is not None]

    def _yoy(self, df, row_name: str) -> float | None:
        vals = self._get_row_values(df, row_name)
        if len(vals) < 2 or vals[1] == 0:
            return None
        return (vals[0] - vals[1]) / abs(vals[1])

    def _cagr(self, df, row_name: str) -> float | None:
        vals = self._get_row_values(df, row_name)
        if len(vals) < 2 or vals[-1] <= 0 or vals[0] <= 0:
            return None
        n = len(vals) - 1
        return (vals[0] / vals[-1]) ** (1 / n) - 1

    def _score(self, metrics: dict) -> float:
        cagr = metrics.get("revenue_cagr")
        if cagr is None:
            return 5.0
        if cagr > 0.25:
            return 9.0
        if cagr > 0.15:
            return 8.0
        if cagr > 0.10:
            return 7.0
        if cagr > 0.05:
            return 6.0
        if cagr > 0:
            return 5.0
        return 3.0

    def _assess(self, score: float) -> str:
        if score >= 7:
            return "高成长"
        if score >= 5:
            return "稳定增长"
        return "增长放缓"

    def _build_details(self, metrics: dict) -> str:
        parts = []
        for name, val in metrics.items():
            if val is not None:
                parts.append(f"{name}: {val:.2%}")
        return ", ".join(parts)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_growth.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add deep_lens/analysis/growth.py tests/test_growth.py
git commit -m "feat: add growth analysis module"
```

---

### Task 8: Financial Health Analysis

**Files:**
- Create: `deep_lens/analysis/health.py`
- Create: `tests/test_health.py`

**Step 1: Write the failing test**

```python
# tests/test_health.py
import pandas as pd
from deep_lens.analysis.health import HealthAnalyzer
from deep_lens.models import FinancialData


def _make_financials() -> FinancialData:
    years = pd.to_datetime(["2024", "2023", "2022", "2021"])
    income = pd.DataFrame(
        {"TotalRevenue": [380e9] * 4, "NetIncome": [95e9] * 4},
        index=years,
    ).T
    balance = pd.DataFrame(
        {"TotalAssets": [350e9] * 4,
         "TotalDebt": [110e9] * 4,
         "CurrentAssets": [130e9] * 4,
         "CurrentLiabilities": [150e9] * 4},
        index=years,
    ).T
    cash_flow = pd.DataFrame(
        {"FreeCashFlow": [110e9, 100e9, 95e9, 80e9]},
        index=years,
    ).T
    return FinancialData(
        symbol="AAPL", income_statement=income,
        balance_sheet=balance, cash_flow=cash_flow,
    )


def test_health_returns_result():
    analyzer = HealthAnalyzer()
    result = analyzer.analyze(_make_financials())
    assert result.dimension == "health"
    assert 1 <= result.score <= 10
    assert "debt_to_assets" in result.metrics
    assert "current_ratio" in result.metrics


def test_health_debt_ratio():
    analyzer = HealthAnalyzer()
    result = analyzer.analyze(_make_financials())
    # debt_to_assets = 110e9 / 350e9 ≈ 0.314
    assert result.metrics["debt_to_assets"] is not None
    assert 0.30 < result.metrics["debt_to_assets"] < 0.33
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_health.py -v`
Expected: FAIL with ImportError

**Step 3: Write implementation**

```python
# deep_lens/analysis/health.py
"""Financial health analysis: debt ratio, current ratio, free cash flow."""

from __future__ import annotations

from deep_lens.models import AnalysisResult, FinancialData


class HealthAnalyzer:
    """Analyze financial health and stability."""

    def analyze(self, financials: FinancialData) -> AnalysisResult:
        balance = financials.balance_sheet
        cash_flow = financials.cash_flow

        total_assets = self._get_latest(balance, "TotalAssets")
        total_debt = self._get_latest(balance, "TotalDebt")
        current_assets = self._get_latest(balance, "CurrentAssets")
        current_liabilities = self._get_latest(balance, "CurrentLiabilities")
        fcf = self._get_latest(cash_flow, "FreeCashFlow")

        debt_to_assets = (
            total_debt / total_assets
            if total_debt is not None and total_assets and total_assets != 0
            else None
        )
        current_ratio = (
            current_assets / current_liabilities
            if current_assets is not None
            and current_liabilities
            and current_liabilities != 0
            else None
        )

        metrics = {
            "debt_to_assets": debt_to_assets,
            "current_ratio": current_ratio,
            "free_cash_flow": fcf,
        }
        score = self._score(metrics)

        return AnalysisResult(
            symbol=financials.symbol,
            dimension="health",
            score=score,
            metrics=metrics,
            assessment=self._assess(score),
            details=self._build_details(metrics),
        )

    def _get_latest(self, df, row_name: str) -> float | None:
        if row_name in df.index:
            val = df.loc[row_name].iloc[0]
            if val is not None:
                return float(val)
        return None

    def _score(self, metrics: dict) -> float:
        scores = []
        debt_ratio = metrics.get("debt_to_assets")
        if debt_ratio is not None:
            if debt_ratio < 0.2:
                scores.append(9)
            elif debt_ratio < 0.4:
                scores.append(7)
            elif debt_ratio < 0.6:
                scores.append(5)
            else:
                scores.append(3)

        cr = metrics.get("current_ratio")
        if cr is not None:
            if cr > 2.0:
                scores.append(9)
            elif cr > 1.5:
                scores.append(7)
            elif cr > 1.0:
                scores.append(5)
            else:
                scores.append(3)

        fcf = metrics.get("free_cash_flow")
        if fcf is not None:
            if fcf > 0:
                scores.append(8)
            else:
                scores.append(3)

        return sum(scores) / len(scores) if scores else 5.0

    def _assess(self, score: float) -> str:
        if score >= 7:
            return "健康"
        if score >= 5:
            return "一般"
        return "需关注"

    def _build_details(self, metrics: dict) -> str:
        parts = []
        for name, val in metrics.items():
            if val is not None:
                if name == "free_cash_flow":
                    parts.append(f"{name}: {val:,.0f}")
                else:
                    parts.append(f"{name}: {val:.2f}")
        return ", ".join(parts)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_health.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add deep_lens/analysis/health.py tests/test_health.py
git commit -m "feat: add financial health analysis module"
```

---

### Task 9: Peer Comparator

**Files:**
- Create: `deep_lens/analysis/comparator.py`
- Create: `tests/test_comparator.py`

**Step 1: Write the failing test**

```python
# tests/test_comparator.py
from deep_lens.analysis.comparator import PeerComparator
from deep_lens.models import AnalysisResult


def test_comparator_aggregate():
    results_a = [
        AnalysisResult(symbol="AAPL", dimension="valuation", score=6, metrics={"pe_ratio": 30}, assessment="合理", details=""),
        AnalysisResult(symbol="AAPL", dimension="profitability", score=8, metrics={"roe": 1.5}, assessment="优秀", details=""),
    ]
    results_b = [
        AnalysisResult(symbol="MSFT", dimension="valuation", score=5, metrics={"pe_ratio": 35}, assessment="合理", details=""),
        AnalysisResult(symbol="MSFT", dimension="profitability", score=7, metrics={"roe": 0.4}, assessment="优秀", details=""),
    ]
    comparator = PeerComparator()
    table = comparator.compare({"AAPL": results_a, "MSFT": results_b})

    assert "AAPL" in table
    assert "MSFT" in table
    assert "overall_score" in table["AAPL"]
    assert "overall_score" in table["MSFT"]
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_comparator.py -v`
Expected: FAIL with ImportError

**Step 3: Write implementation**

```python
# deep_lens/analysis/comparator.py
"""Peer comparison across multiple stocks."""

from __future__ import annotations

from deep_lens.models import AnalysisResult

# Weight per dimension for overall score
WEIGHTS: dict[str, float] = {
    "valuation": 0.25,
    "profitability": 0.25,
    "growth": 0.30,
    "health": 0.20,
}


class PeerComparator:
    """Compare analysis results across multiple stocks."""

    def compare(
        self, all_results: dict[str, list[AnalysisResult]]
    ) -> dict[str, dict]:
        """Build comparison table from per-stock analysis results.

        Returns dict keyed by symbol with dimension scores and overall score.
        """
        table: dict[str, dict] = {}
        for symbol, results in all_results.items():
            entry: dict[str, float | None] = {}
            weighted_sum = 0.0
            total_weight = 0.0
            for r in results:
                entry[r.dimension] = r.score
                weight = WEIGHTS.get(r.dimension, 0)
                weighted_sum += r.score * weight
                total_weight += weight
            entry["overall_score"] = (
                round(weighted_sum / total_weight, 2) if total_weight > 0 else None
            )
            table[symbol] = entry
        return table
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_comparator.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add deep_lens/analysis/comparator.py tests/test_comparator.py
git commit -m "feat: add peer comparator module"
```

---

### Task 10: Terminal Report (rich output)

**Files:**
- Create: `deep_lens/report/__init__.py`
- Create: `deep_lens/report/terminal.py`
- Create: `tests/test_terminal.py`

**Step 1: Write the failing test**

```python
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
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_terminal.py -v`
Expected: FAIL with ImportError

**Step 3: Write implementation**

```python
# deep_lens/report/__init__.py
"""Report generation modules."""

# deep_lens/report/terminal.py
"""Rich terminal report output."""

from __future__ import annotations

from rich.console import Console
from rich.table import Table

from deep_lens.models import AnalysisResult, StockInfo


class TerminalReporter:
    """Render analysis results to the terminal using rich."""

    def render_info(self, info: StockInfo, console: Console | None = None) -> None:
        console = console or Console()
        table = Table(title=f"{info.symbol} - {info.name}")
        table.add_column("Field", style="cyan")
        table.add_column("Value", style="green")
        table.add_row("Sector", info.sector)
        table.add_row("Industry", info.industry)
        table.add_row("Market Cap", f"${info.market_cap:,.0f}")
        table.add_row("Price", f"${info.current_price:,.2f}")
        console.print(table)

    def render_analysis(
        self,
        results: list[AnalysisResult],
        overall_score: float,
        console: Console | None = None,
    ) -> None:
        console = console or Console()
        table = Table(title="Fundamental Analysis")
        table.add_column("Dimension", style="cyan")
        table.add_column("Score", justify="right", style="green")
        table.add_column("Assessment", style="yellow")
        table.add_column("Details")

        for r in results:
            table.add_row(
                r.dimension,
                f"{r.score:.1f}/10",
                r.assessment,
                r.details,
            )

        console.print(table)
        color = "green" if overall_score >= 7 else "yellow" if overall_score >= 5 else "red"
        console.print(f"\n[bold {color}]Overall Score: {overall_score:.1f} / 10[/bold {color}]")

    def render_comparison(
        self, table_data: dict[str, dict], console: Console | None = None
    ) -> None:
        console = console or Console()
        if not table_data:
            console.print("[yellow]No data to compare.[/yellow]")
            return

        table = Table(title="Peer Comparison")
        table.add_column("Symbol", style="cyan")

        # Collect all dimensions from first entry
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
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_terminal.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add deep_lens/report/ tests/test_terminal.py
git commit -m "feat: add rich terminal report output"
```

---

### Task 11: CSV Export

**Files:**
- Create: `deep_lens/report/export.py`
- Create: `tests/test_export.py`

**Step 1: Write the failing test**

```python
# tests/test_export.py
import csv
from pathlib import Path
from deep_lens.report.export import CsvExporter
from deep_lens.models import AnalysisResult


def test_export_csv(tmp_path):
    results = [
        AnalysisResult(
            symbol="AAPL", dimension="valuation", score=6.0,
            metrics={"pe_ratio": 30.0, "pb_ratio": 45.0},
            assessment="合理", details="PE: 30",
        ),
        AnalysisResult(
            symbol="AAPL", dimension="growth", score=7.0,
            metrics={"revenue_yoy": 0.11},
            assessment="高成长", details="Revenue YoY: 11%",
        ),
    ]
    out_path = tmp_path / "report.csv"
    exporter = CsvExporter()
    exporter.export(results, overall_score=6.5, path=out_path)

    assert out_path.exists()
    with open(out_path) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 2
    assert rows[0]["dimension"] == "valuation"
    assert rows[0]["score"] == "6.0"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_export.py -v`
Expected: FAIL with ImportError

**Step 3: Write implementation**

```python
# deep_lens/report/export.py
"""CSV export for analysis results."""

from __future__ import annotations

import csv
from pathlib import Path

from deep_lens.models import AnalysisResult


class CsvExporter:
    """Export analysis results to CSV."""

    def export(
        self,
        results: list[AnalysisResult],
        overall_score: float,
        path: str | Path = "report.csv",
    ) -> Path:
        path = Path(path)
        with open(path, "w", newline="") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["symbol", "dimension", "score", "assessment", "details"],
            )
            writer.writeheader()
            for r in results:
                writer.writerow({
                    "symbol": r.symbol,
                    "dimension": r.dimension,
                    "score": str(r.score),
                    "assessment": r.assessment,
                    "details": r.details,
                })
        return path
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_export.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add deep_lens/report/export.py tests/test_export.py
git commit -m "feat: add CSV export for analysis results"
```

---

### Task 12: Wire Up CLI Commands

**Files:**
- Modify: `deep_lens/cli.py`
- Create: `tests/test_cli_integration.py`

**Step 1: Write the failing test**

```python
# tests/test_cli_integration.py
from unittest.mock import MagicMock, patch
import pandas as pd
from typer.testing import CliRunner
from deep_lens.cli import app

runner = CliRunner()


def _mock_ticker():
    mock = MagicMock()
    mock.info = {
        "symbol": "AAPL", "longName": "Apple Inc.",
        "sector": "Technology", "industry": "Consumer Electronics",
        "marketCap": 3e12, "currentPrice": 195.0, "currency": "USD",
    }
    years = pd.to_datetime(["2024", "2023", "2022", "2021"])
    mock.income_stmt = pd.DataFrame(
        {"TotalRevenue": [380e9, 360e9, 320e9, 280e9],
         "NetIncome": [95e9, 90e9, 75e9, 60e9],
         "GrossProfit": [170e9, 165e9, 150e9, 130e9]},
        index=years,
    ).T
    mock.balance_sheet = pd.DataFrame(
        {"TotalAssets": [350e9, 340e9, 350e9, 350e9],
         "StockholdersEquity": [62e9, 60e9, 50e9, 63e9],
         "TotalDebt": [110e9, 111e9, 120e9, 125e9],
         "CurrentAssets": [130e9, 120e9, 135e9, 130e9],
         "CurrentLiabilities": [150e9, 145e9, 150e9, 125e9]},
        index=years,
    ).T
    mock.cash_flow = pd.DataFrame(
        {"FreeCashFlow": [110e9, 100e9, 95e9, 80e9]},
        index=years,
    ).T
    return mock


@patch("deep_lens.data.fetcher.yf.Ticker")
def test_info_command(mock_ticker_cls):
    mock_ticker_cls.return_value = _mock_ticker()
    result = runner.invoke(app, ["info", "AAPL"])
    assert result.exit_code == 0
    assert "Apple" in result.stdout


@patch("deep_lens.data.fetcher.yf.Ticker")
def test_report_command(mock_ticker_cls):
    mock_ticker_cls.return_value = _mock_ticker()
    result = runner.invoke(app, ["report", "AAPL"])
    assert result.exit_code == 0
    assert "Overall Score" in result.stdout or "overall" in result.stdout.lower()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_cli_integration.py -v`
Expected: FAIL

**Step 3: Rewrite cli.py with all commands**

```python
# deep_lens/cli.py
"""CLI entry point for Deep Lens."""

from __future__ import annotations

from typing import Optional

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


def _run_all_analysis(symbol: str) -> tuple[list[AnalysisResult], float]:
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
def compare(symbols: list[str]) -> None:
    """Compare multiple stocks side by side."""
    all_results: dict[str, list[AnalysisResult]] = {}
    for s in symbols:
        s = s.upper()
        results, _ = _run_all_analysis(s)
        all_results[s] = results

    comparator = PeerComparator()
    table_data = comparator.compare(all_results)
    reporter.render_comparison(table_data)


if __name__ == "__main__":
    app()
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_cli_integration.py -v`
Expected: PASS

**Step 5: Run all tests**

Run: `pytest -v`
Expected: ALL PASS

**Step 6: Commit**

```bash
git add deep_lens/cli.py tests/test_cli_integration.py
git commit -m "feat: wire up all CLI commands"
```

---

### Task 13: Final Integration Test & Cleanup

**Step 1: Run full test suite**

Run: `pytest -v --tb=short`
Expected: ALL PASS

**Step 2: Test CLI manually (with real network, optional)**

Run: `deep-lens info AAPL`
Expected: Shows Apple company info table

Run: `deep-lens report AAPL`
Expected: Shows full analysis report with overall score

**Step 3: Add .gitignore**

Create `.gitignore`:
```
__pycache__/
*.pyc
*.egg-info/
dist/
build/
data/cache.db
.pytest_cache/
```

**Step 4: Commit**

```bash
git add .gitignore
git commit -m "chore: add .gitignore"
```
