# tests/test_comparator.py
from deep_lens.analysis.comparator import PeerComparator
from deep_lens.models import AnalysisResult


def test_comparator_aggregate():
    results_a = [
        AnalysisResult(symbol="AAPL", dimension="valuation", score=6, metrics={"pe_ratio": 30}, assessment="合理", details=""),
        AnalysisResult(symbol="AAPL", dimension="profitability", score=8, metrics={"roe": 1.5}, assessment="优秀", details=""),
    ]
    results_b = [
        AnalysisResult(symbol="MSFT", dimension="valuation", score=5, metrics={"pe_ratio": 35}, assessment="合理", details=""),
        AnalysisResult(symbol="MSFT", dimension="profitability", score=7, metrics={"roe": 0.4}, assessment="优秀", details=""),
    ]
    comparator = PeerComparator()
    table = comparator.compare({"AAPL": results_a, "MSFT": results_b})

    assert "AAPL" in table
    assert "MSFT" in table
    assert "overall_score" in table["AAPL"]
    assert "overall_score" in table["MSFT"]
