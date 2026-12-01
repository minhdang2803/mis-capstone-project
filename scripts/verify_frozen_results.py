"""
Checks that existing benchmark results still describe the frozen system, without calling Gemini.

B1 (plain OSRM) is deterministic, so replaying it must give, for every scenario, the same distance,
the same judge verdict and the same minimum margin as the stored CSV. A match shows the scenario
file, the OSRM map and the judge are unchanged since that run. Together with `git diff <run commit>
rq1-frozen -- app/` (which shows whether the systems' code changed), this decides whether a result
file can be reported as a result of the frozen system.

Usage: .venv/bin/python scripts/verify_frozen_results.py data/results_rq1_v2_reflector2.csv [more.csv ...]
Requires OSRM. Exit code 1 on any mismatch.
"""
import csv
import json
import os
import sys

os.environ["OSRM_CACHE_ENABLED"] = "false"
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.baselines import osrm_baseline
from app.services.evaluation import evaluate_route

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def replay_b1(results_csv, scenarios_path):
    with open(scenarios_path, encoding="utf-8") as f:
        scenarios = {s["id"]: s for s in json.load(f)}
    with open(results_csv, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["system"] == "B1_OSRM"]
    mismatches = []
    for r in rows:
        s = scenarios[int(r["scenario_id"])]
        out = osrm_baseline([s["origin"]["lat"], s["origin"]["lon"]], [s["destination"]["lat"], s["destination"]["lon"]])
        km = out["current_route"]["distance_m"] / 1000.0
        ev = evaluate_route(out["current_route"]["coordinates"], s["ground_truth_hazards"])
        same = (
            abs(km - float(r["distance_km"])) < 0.005
            and str(ev["is_safe"]) == r["judge_safe"]
            and abs(ev["min_margin_m"] - float(r["min_margin_m"])) < 0.2
        )
        if not same:
            mismatches.append((r["scenario_id"], r.get("run"), round(km, 3), r["distance_km"], ev["min_margin_m"], r["min_margin_m"]))
    return len(rows), mismatches


def main():
    files = sys.argv[1:] or [os.path.join(ROOT, "data", "results_rq1_v2_reflector2.csv")]
    scenarios = os.path.join(ROOT, "data", "scenarios_v2.json")
    failed = False
    for path in files:
        n, bad = replay_b1(path, scenarios)
        print(f"{path}: {n} B1 row(s) replayed, {len(bad)} mismatch(es)")
        for b in bad:
            print("  MISMATCH scenario %s run %s: now %s km / margin %s, stored %s km / margin %s" % (b[0], b[1], b[2], b[4], b[3], b[5]))
        failed |= bool(bad)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
