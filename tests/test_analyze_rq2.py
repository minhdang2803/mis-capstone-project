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


def test_significant_loss_from_0_to_1_does_not_support_h2():
    # budget 1 is significantly WORSE than budget 0: a two-sided test is significant, but H2 needs a gain
    runs = {k: {i: row(k == 0, refl=0) for i in range(1, 11)} for k in ar.LEVELS}
    result = ar.analyze(runs, out=lambda s: None)
    assert result["pairs"]["0-1"]["only_lower"] == 10 and result["pairs"]["0-1"]["significant"]
    # 1->2 and 2->3 are flat, so only the direction check can reject H2 here
    assert not result["pairs"]["1-2"]["significant"] and not result["pairs"]["2-3"]["significant"]
    assert result["clean"] and not result["h2_supported"]


def test_gain_after_round_one_rejects_h2_when_0_to_1_is_significant():
    ids = range(1, 21)  # 20 scenarios, so both 0->1 (8/0) and 1->2 (8/0) reach alpha/3
    avoided = {0: set(), 1: set(range(1, 9)), 2: set(range(1, 17)), 3: set(range(1, 17))}
    runs = {k: {i: row(i in avoided[k]) for i in ids} for k in ar.LEVELS}
    result = ar.analyze(runs, out=lambda s: None)
    assert result["pairs"]["0-1"]["significant"] and result["pairs"]["1-2"]["significant"]
    assert not result["h2_supported"]


def test_a_pass_that_ended_early_makes_the_comparison_unclean():
    runs = runs_with({0: set(), 1: set(range(1, 9)), 2: set(range(1, 9)), 3: set(range(1, 9))})
    del runs[3][10]  # budget 3 wrote one row fewer
    lines = []
    result = ar.analyze(runs, out=lines.append)
    assert not result["clean"] and not result["h2_supported"]
    assert any("do not cover the same scenarios" in line for line in lines)


def test_rq1_check_uses_the_full_set_even_with_exclusions():
    runs = {k: {i: row(i <= 35) for i in range(1, 43)} for k in ar.LEVELS}
    result = ar.analyze(runs, out=lambda s: None, exclude=(7, 39))
    assert result["n_scenarios"] == 40 and result["excluded"] == [7, 39]
    assert result["k2_matches_rq1"] is True


def test_driver_refuses_reuse_cache_with_an_empty_cache(tmp_path):
    scen = tmp_path / "s.json"
    scen.write_text('[{"id": 1}]')
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", "run_rq2_ablation.py"), "--scenarios", str(scen),
         "--prefix", str(tmp_path / "r"), "--cache-dir", str(tmp_path / "c"), "--reuse-cache", "--yes"],
        capture_output=True, text=True, cwd=ROOT)
    assert proc.returncode != 0 and "holds no cache entry" in (proc.stdout + proc.stderr)


def test_driver_counts_missing_cache_entries_in_the_estimate(tmp_path):
    scen = tmp_path / "s.json"
    scen.write_text('[{"id": 1}, {"id": 2}, {"id": 3}]')
    (tmp_path / "c").mkdir()
    (tmp_path / "c" / "a.json").write_text("{}")
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", "run_rq2_ablation.py"), "--scenarios", str(scen),
         "--prefix", str(tmp_path / "r"), "--cache-dir", str(tmp_path / "c"), "--reuse-cache"],
        capture_output=True, text=True, cwd=ROOT)
    assert "about 6 Gemini requests" in proc.stdout  # 2 missing entries + 4 pings


def test_check_pass_stops_on_errors_or_missing_rows(tmp_path):
    import run_rq2_ablation as drv
    import pytest
    out = tmp_path / "r.csv"
    out.write_text("scenario_id,system,error\n1,PROPOSED,\n2,PROPOSED,PerceptionError: 503\n")
    with pytest.raises(SystemExit):
        drv.check_pass(str(out), 2)
    out.write_text("scenario_id,system,error\n1,PROPOSED,\n")
    with pytest.raises(SystemExit):
        drv.check_pass(str(out), 2)
    out.write_text("scenario_id,system,error\n1,PROPOSED,\n2,PROPOSED,\n1,B1_OSRM,\n")
    drv.check_pass(str(out), 2)  # clean: no exit


def test_driver_refuses_to_overwrite_a_summary_file(tmp_path):
    scen = tmp_path / "s.json"
    scen.write_text('[{"id": 1}]')
    (tmp_path / "r_k0_summary.json").write_text("{}")
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", "run_rq2_ablation.py"), "--scenarios", str(scen),
         "--prefix", str(tmp_path / "r"), "--cache-dir", str(tmp_path / "c"), "--yes"],
        capture_output=True, text=True, cwd=ROOT)
    assert proc.returncode != 0 and "refusing to overwrite" in (proc.stdout + proc.stderr)


def test_extended_flags_equivalence_and_holm():
    # budgets 1, 2, 3 identical over 60 scenarios; budget 0 clearly worse
    ids = range(1, 61)
    good = set(range(1, 49))
    runs = {0: {i: row(False) for i in ids}, 1: {i: row(i in good) for i in ids},
            2: {i: row(i in good) for i in ids}, 3: {i: row(i in good) for i in ids}}
    lines = []
    res = ar.extended(runs, list(ids), 0.10, out=lines.append)
    assert res["vs_top"][2]["equivalent"] and res["vs_top"][1]["equivalent"]
    assert not res["vs_top"][0]["equivalent"]
    assert res["holm_adjacent"]["0-1"] < 0.001 and res["holm_adjacent"]["1-2"] == 1.0
    assert res["cochran_q"]["p"] < 0.001


def test_extended_requires_an_explicit_delta():
    proc = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "analyze_rq2.py"), "--prefix",
                           os.path.join(ROOT, "data", "results_rq2c"), "--extended"], capture_output=True, text=True)
    assert proc.returncode != 0 and "--delta" in (proc.stderr + proc.stdout)
