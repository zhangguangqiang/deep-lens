# tests/test_growth.py
import pandas as pd
from deep_lens.analysis.growth import GrowthAnalyzer
from deep_lens.models import FinancialData


def _make_financials():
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
    assert result.metrics["revenue_yoy"] is not None
    assert 0.10 < result.metrics["revenue_yoy"] < 0.13


def test_growth_cagr():
    analyzer = GrowthAnalyzer()
    result = analyzer.analyze(_make_financials())
    assert "revenue_cagr" in result.metrics
    assert result.metrics["revenue_cagr"] is not None
    assert 0.10 < result.metrics["revenue_cagr"] < 0.15
