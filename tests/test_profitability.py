# tests/test_profitability.py
import pandas as pd
from deep_lens.analysis.profitability import ProfitabilityAnalyzer
from deep_lens.models import FinancialData


def _make_financials():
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
    assert result.metrics["roe"] is not None
    assert result.metrics["roe"] > 1.0
