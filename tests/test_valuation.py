# tests/test_valuation.py
import pandas as pd
from deep_lens.analysis.valuation import ValuationAnalyzer
from deep_lens.models import FinancialData, StockInfo


def _make_info(**overrides):
    defaults = dict(
        symbol="AAPL", name="Apple", sector="Tech", industry="CE",
        market_cap=3e12, current_price=195.0,
    )
    defaults.update(overrides)
    return StockInfo(**defaults)


def _make_financials():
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
    assert result.metrics["pe_ratio"] is not None
    assert 25 < result.metrics["pe_ratio"] < 40
