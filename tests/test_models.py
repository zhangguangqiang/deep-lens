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
