"""Growth analysis: revenue/income YoY growth, CAGR."""

from __future__ import annotations
from deep_lens.models import AnalysisResult, FinancialData


class GrowthAnalyzer:
    def analyze(self, financials: FinancialData) -> AnalysisResult:
        income = financials.income_statement
        revenue_yoy = self._yoy(income, "TotalRevenue")
        net_income_yoy = self._yoy(income, "NetIncome")
        revenue_cagr = self._cagr(income, "TotalRevenue")
        metrics = {"revenue_yoy": revenue_yoy, "net_income_yoy": net_income_yoy, "revenue_cagr": revenue_cagr}
        score = self._score(metrics)
        return AnalysisResult(
            symbol=financials.symbol, dimension="growth", score=score,
            metrics=metrics, assessment=self._assess(score), details=self._build_details(metrics),
        )

    def _get_row_values(self, df, row_name):
        if row_name not in df.index: return []
        return [float(v) for v in df.loc[row_name].values if v is not None]

    def _yoy(self, df, row_name):
        vals = self._get_row_values(df, row_name)
        if len(vals) < 2 or vals[1] == 0: return None
        return (vals[0] - vals[1]) / abs(vals[1])

    def _cagr(self, df, row_name):
        vals = self._get_row_values(df, row_name)
        if len(vals) < 2 or vals[-1] <= 0 or vals[0] <= 0: return None
        n = len(vals) - 1
        return (vals[0] / vals[-1]) ** (1 / n) - 1

    def _score(self, metrics):
        cagr = metrics.get("revenue_cagr")
        if cagr is None: return 5.0
        if cagr > 0.25: return 9.0
        if cagr > 0.15: return 8.0
        if cagr > 0.10: return 7.0
        if cagr > 0.05: return 6.0
        if cagr > 0: return 5.0
        return 3.0

    def _assess(self, score):
        if score >= 7: return "高成长"
        if score >= 5: return "稳定增长"
        return "增长放缓"

    def _build_details(self, metrics):
        parts = []
        for name, val in metrics.items():
            if val is not None: parts.append(f"{name}: {val:.2%}")
        return ", ".join(parts)
