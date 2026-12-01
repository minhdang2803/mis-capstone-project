"""Offline tests for the pre-registered held-out analysis."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import analyze_heldout as ah  # noqa: E402


def row(safe, overhead="0.5", recall="1.0", error=""):
    return {"judge_safe": str(safe), "error": error, "overhead_km": overhead, "extraction_recall": recall}


def test_clopper_pearson_matches_known_values():
    lo, hi = ah.clopper_pearson(35, 42)
    assert abs(lo - 0.6864) < 0.002 and abs(hi - 0.9303) < 0.002
    assert ah.clopper_pearson(0, 10)[0] == 0.0 and ah.clopper_pearson(10, 10)[1] == 1.0


def test_analysis_reports_primary_test_and_splits_failures():
    ids = range(1, 7)
    runs = {
        "PROPOSED": {i: row(i != 6, recall="0.5" if i == 6 else "1.0") for i in ids},
        "B2PLUS_VERIFIER": {i: row(i <= 2) for i in ids},
    }
    scenarios = [{"id": i, "source_type": "news" if i <= 2 else "synthetic"} for i in ids]
    lines = []
    result = ah.analyze(runs, scenarios, out=lines.append)
    assert result["primary"][:2] == (3, 0)  # PROPOSED alone solves 3, 4, 5
    text = "\n".join(lines)
    assert "perception missed a hazard: [6]" in text
    assert "2 news, 4 synthetic" in text
