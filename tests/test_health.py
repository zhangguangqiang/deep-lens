# tests/test_health.py
import pandas as pd
from deep_lens.analysis.health import HealthAnalyzer
from deep_lens.models import FinancialData


def _make_financials():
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
    assert result.metrics["debt_to_assets"] is not None
    assert 0.30 < result.metrics["debt_to_assets"] < 0.33
