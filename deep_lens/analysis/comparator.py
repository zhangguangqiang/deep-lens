"""Peer comparison across multiple stocks."""

from __future__ import annotations
from deep_lens.models import AnalysisResult

WEIGHTS = {
    "valuation": 0.25,
    "profitability": 0.25,
    "growth": 0.30,
    "health": 0.20,
}


class PeerComparator:
    def compare(self, all_results):
        table = {}
        for symbol, results in all_results.items():
            entry = {}
            weighted_sum = 0.0
            total_weight = 0.0
            for r in results:
                entry[r.dimension] = r.score
                weight = WEIGHTS.get(r.dimension, 0)
                weighted_sum += r.score * weight
                total_weight += weight
            entry["overall_score"] = round(weighted_sum / total_weight, 2) if total_weight > 0 else None
            table[symbol] = entry
        return table
