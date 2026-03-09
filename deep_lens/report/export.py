"""CSV export for analysis results."""

from __future__ import annotations

import csv
from pathlib import Path

from deep_lens.models import AnalysisResult


class CsvExporter:
    def export(self, results, overall_score, path="report.csv"):
        path = Path(path)
        with open(path, "w", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=["symbol", "dimension", "score", "assessment", "details"],
            )
            writer.writeheader()
            for r in results:
                writer.writerow({
                    "symbol": r.symbol, "dimension": r.dimension,
                    "score": str(r.score), "assessment": r.assessment, "details": r.details,
                })
        return path
