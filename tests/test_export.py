# tests/test_export.py
import csv
from pathlib import Path
from deep_lens.report.export import CsvExporter
from deep_lens.models import AnalysisResult


def test_export_csv(tmp_path):
    results = [
        AnalysisResult(
            symbol="AAPL", dimension="valuation", score=6.0,
            metrics={"pe_ratio": 30.0, "pb_ratio": 45.0},
            assessment="合理", details="PE: 30",
        ),
        AnalysisResult(
            symbol="AAPL", dimension="growth", score=7.0,
            metrics={"revenue_yoy": 0.11},
            assessment="高成长", details="Revenue YoY: 11%",
        ),
    ]
    out_path = tmp_path / "report.csv"
    exporter = CsvExporter()
    exporter.export(results, overall_score=6.5, path=out_path)

    assert out_path.exists()
    with open(out_path) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 2
    assert rows[0]["dimension"] == "valuation"
    assert rows[0]["score"] == "6.0"
