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
