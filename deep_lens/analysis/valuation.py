"""Valuation analysis: PE, PB, PS, EV/EBITDA."""

from __future__ import annotations

from deep_lens.models import AnalysisResult, FinancialData, StockInfo


class ValuationAnalyzer:
    """Analyze stock valuation multiples."""

    def analyze(self, info: StockInfo, financials: FinancialData) -> AnalysisResult:
        income = financials.income_statement
        balance = financials.balance_sheet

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

    def _get_latest(self, df, row_name):
        if row_name in df.index:
            val = df.loc[row_name].iloc[0]
            if val is not None:
                return float(val)
        return None

    def _score(self, metrics):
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

    def _assess(self, score):
        if score >= 7:
            return "低估"
        if score >= 4:
            return "合理"
        return "高估"

    def _build_details(self, metrics, assessment):
        parts = []
        for name, val in metrics.items():
            if val is not None:
                parts.append(f"{name}: {val:.2f}")
        return f"Valuation is {assessment}. " + ", ".join(parts)
