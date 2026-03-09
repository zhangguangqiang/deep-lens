"""Profitability analysis: ROE, ROA, net margin, gross margin."""

from __future__ import annotations

from deep_lens.models import AnalysisResult, FinancialData


class ProfitabilityAnalyzer:
    def analyze(self, financials: FinancialData) -> AnalysisResult:
        income = financials.income_statement
        balance = financials.balance_sheet

        net_income = self._get_latest(income, "NetIncome")
        revenue = self._get_latest(income, "TotalRevenue")
        gross_profit = self._get_latest(income, "GrossProfit")
        total_assets = self._get_latest(balance, "TotalAssets")
        equity = self._get_latest(balance, "StockholdersEquity")

        roe = net_income / equity if net_income and equity and equity != 0 else None
        roa = net_income / total_assets if net_income and total_assets and total_assets != 0 else None
        net_margin = net_income / revenue if net_income and revenue and revenue != 0 else None
        gross_margin = gross_profit / revenue if gross_profit and revenue and revenue != 0 else None

        metrics = {"roe": roe, "roa": roa, "net_margin": net_margin, "gross_margin": gross_margin}
        score = self._score(metrics)

        return AnalysisResult(
            symbol=financials.symbol,
            dimension="profitability",
            score=score,
            metrics=metrics,
            assessment=self._assess(score),
            details=self._build_details(metrics),
        )

    def _get_latest(self, df, row_name):
        if row_name in df.index:
            val = df.loc[row_name].iloc[0]
            if val is not None:
                return float(val)
        return None

    def _score(self, metrics):
        scores = []
        roe = metrics.get("roe")
        if roe is not None:
            if roe > 0.25:
                scores.append(9)
            elif roe > 0.15:
                scores.append(7)
            elif roe > 0.10:
                scores.append(5)
            else:
                scores.append(3)
        net_margin = metrics.get("net_margin")
        if net_margin is not None:
            if net_margin > 0.20:
                scores.append(9)
            elif net_margin > 0.10:
                scores.append(7)
            elif net_margin > 0.05:
                scores.append(5)
            else:
                scores.append(3)
        return sum(scores) / len(scores) if scores else 5.0

    def _assess(self, score):
        if score >= 7:
            return "优秀"
        if score >= 5:
            return "良好"
        return "一般"

    def _build_details(self, metrics):
        parts = []
        for name, val in metrics.items():
            if val is not None:
                parts.append(f"{name}: {val:.2%}")
        return ", ".join(parts)
