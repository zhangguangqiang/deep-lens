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
