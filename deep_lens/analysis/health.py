"""Financial health analysis: debt ratio, current ratio, free cash flow."""

from __future__ import annotations
from deep_lens.models import AnalysisResult, FinancialData


class HealthAnalyzer:
    def analyze(self, financials: FinancialData) -> AnalysisResult:
        balance = financials.balance_sheet
        cash_flow = financials.cash_flow

        total_assets = self._get_latest(balance, "TotalAssets")
        total_debt = self._get_latest(balance, "TotalDebt")
        current_assets = self._get_latest(balance, "CurrentAssets")
        current_liabilities = self._get_latest(balance, "CurrentLiabilities")
        fcf = self._get_latest(cash_flow, "FreeCashFlow")

        debt_to_assets = total_debt / total_assets if total_debt is not None and total_assets and total_assets != 0 else None
        current_ratio = current_assets / current_liabilities if current_assets is not None and current_liabilities and current_liabilities != 0 else None

        metrics = {"debt_to_assets": debt_to_assets, "current_ratio": current_ratio, "free_cash_flow": fcf}
        score = self._score(metrics)

        return AnalysisResult(
            symbol=financials.symbol, dimension="health", score=score,
            metrics=metrics, assessment=self._assess(score), details=self._build_details(metrics),
        )

    def _get_latest(self, df, row_name):
        if row_name in df.index:
            val = df.loc[row_name].iloc[0]
            if val is not None:
                return float(val)
        return None

    def _score(self, metrics):
        scores = []
        debt_ratio = metrics.get("debt_to_assets")
        if debt_ratio is not None:
            if debt_ratio < 0.2:
                scores.append(9)
            elif debt_ratio < 0.4:
                scores.append(7)
            elif debt_ratio < 0.6:
                scores.append(5)
            else:
                scores.append(3)
        cr = metrics.get("current_ratio")
        if cr is not None:
            if cr > 2.0:
                scores.append(9)
            elif cr > 1.5:
                scores.append(7)
            elif cr > 1.0:
                scores.append(5)
            else:
                scores.append(3)
        fcf = metrics.get("free_cash_flow")
        if fcf is not None:
            if fcf > 0:
                scores.append(8)
            else:
                scores.append(3)
        return sum(scores) / len(scores) if scores else 5.0

    def _assess(self, score):
        if score >= 7:
            return "健康"
        if score >= 5:
            return "一般"
        return "需关注"

    def _build_details(self, metrics):
        parts = []
        for name, val in metrics.items():
            if val is not None:
                if name == "free_cash_flow":
                    parts.append(f"{name}: {val:,.0f}")
                else:
                    parts.append(f"{name}: {val:.2f}")
        return ", ".join(parts)
