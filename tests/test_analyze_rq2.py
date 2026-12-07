"""Offline tests for the RQ2 analysis and the driver's refusals."""
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import analyze_rq2 as ar  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def row(safe, refl=0, lat=1000.0, over="0.5", error=""):
    return {"judge_safe": str(safe), "error": error, "overhead_km": over, "latency_ms": str(lat),
            "reflections": str(refl)}


def runs_with(avoided):
    """avoided: {budget: set of scenario ids avoided}, over scenarios 1..10."""
    return {k: {i: row(i in avoided[k], refl=min(k, 1)) for i in range(1, 11)} for k in ar.LEVELS}


def test_saturating_curve_supports_h2():
    runs = runs_with({0: set(), 1: set(range(1, 9)), 2: set(range(1, 9)), 3: set(range(1, 9))})
    lines = []
    result = ar.analyze(runs, out=lines.append)
    assert result["pairs"]["0-1"]["only_higher"] == 8 and result["pairs"]["0-1"]["significant"]
    assert not result["pairs"]["1-2"]["significant"] and not result["pairs"]["2-3"]["significant"]
    assert result["h2_supported"] and result["clean"]
    assert "SUPPORTED" in "\n".join(lines)


def test_continued_gain_rejects_h2():
    runs = runs_with({0: set(), 1: set(range(1, 4)), 2: set(range(1, 7)), 3: set(range(1, 11))})
    result = ar.analyze(runs, out=lambda s: None)
    assert result["pairs"]["2-3"]["only_higher"] == 4 and result["pairs"]["2-3"]["p"] > ar.ALPHA
    assert not result["h2_supported"]  # 0->1 is 3 vs 0, p = 0.25: not significant either


def test_error_rows_make_the_comparison_unclean_and_block_h2():
    runs = runs_with({0: set(), 1: set(range(1, 9)), 2: set(range(1, 9)), 3: set(range(1, 9))})
    runs[3][9] = row(False, error="PerceptionError: x")
    result = ar.analyze(runs, out=lambda s: None)
    assert not result["clean"] and not result["h2_supported"]


def test_cache_effect_compares_cold_and_warm_latency():
    runs = runs_with({k: set(range(1, 9)) for k in ar.LEVELS})
    for r in runs[2].values():
        r["latency_ms"] = "800.0"
    cold = {i: row(i <= 8, lat=5000.0) for i in range(1, 11)}
    result = ar.analyze(runs, cold, out=lambda s: None)
    eff = result["cache_effect_k2"]
    assert eff["cold"]["median_latency_ms"] == 5000.0 and eff["warm"]["median_latency_ms"] == 800.0
    assert eff["same_verdict"] == 10


def test_exclude_drops_scenarios_from_every_level():
    runs = runs_with({k: set(range(1, 9)) for k in ar.LEVELS})
    result = ar.analyze(runs, out=lambda s: None, exclude=(9, 10))
    assert result["n_scenarios"] == 8 and all(v["n"] == 8 and v["avoided"] == 8 for v in result["levels"].values())


def test_driver_dry_run_prints_the_cost_and_runs_nothing(tmp_path):
    scen = tmp_path / "s.json"
    scen.write_text('[{"id": 1}, {"id": 2}]')
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", "run_rq2_ablation.py"), "--scenarios", str(scen),
         "--prefix", str(tmp_path / "r"), "--cache-dir", str(tmp_path / "c")],
        capture_output=True, text=True, cwd=ROOT)
    assert proc.returncode == 0 and "Dry run" in proc.stdout
    assert "about 7 Gemini requests" in proc.stdout  # 2 extractions + 5 preflight pings
    assert not list(tmp_path.glob("r_*"))


def test_driver_refuses_to_overwrite_existing_results(tmp_path):
    scen = tmp_path / "s.json"
    scen.write_text('[{"id": 1}]')
    (tmp_path / "r_k1.csv").write_text("x")
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", "run_rq2_ablation.py"), "--scenarios", str(scen),
         "--prefix", str(tmp_path / "r"), "--cache-dir", str(tmp_path / "c"), "--yes"],
        capture_output=True, text=True, cwd=ROOT)
    assert proc.returncode != 0 and "refusing to overwrite" in (proc.stdout + proc.stderr)
