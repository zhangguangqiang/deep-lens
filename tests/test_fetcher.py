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
