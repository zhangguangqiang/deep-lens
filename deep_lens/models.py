"""Data models for Deep Lens."""

from __future__ import annotations

from typing import Dict, Optional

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
    metrics: Dict[str, Optional[float]]
    assessment: str
    details: str
