"""
Radius sensitivity (thầy's comment 3): does the avoidance result depend on the flood-zone radius?

Setup (oracle, like scripts/routing_ceiling.py): Perception is bypassed and the ground-truth hazards are handed to
Reasoning + Reflector, so only the radius changes. No LLM is called; OSRM must be running. For each radius r the
radius of EVERY ground-truth hazard is set to r, then:
  matched   the route is judged against the same r (the zone the system believed in);
  vs_std    the same route is judged against the scenario's original radii (the frozen standard).
Both are reported on all scenarios and on the scenarios feasible at r (origin and destination outside every zone).

Usage:
  docker compose up -d osrm
  .venv/bin/python scripts/radius_sensitivity.py --scenarios data/scenarios_v2.json --radii 250,350,500 \
      --out data/radius_sensitivity_v2.json
Refuses to overwrite an existing --out file. OSRM's on-disk cache is switched off so latency is real.
It does not touch app/. Oracle numbers say nothing about Perception quality.
"""
import argparse
import copy
import json
import os
import sys
import time

os.environ["OSRM_CACHE_ENABLED"] = "0"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
sys.path.insert(0, HERE)

from routing_ceiling import route_with_oracle_hazards  # noqa: E402
from app.core.settings import settings  # noqa: E402
from app.services.evaluation import evaluate_route, scenario_feasible  # noqa: E402
from app.services.osrm_service import calculate_route_osrm  # noqa: E402


def with_radius(sc, radius_m):
    """Copy of a scenario whose ground-truth hazards all have radius `radius_m`. The input is not changed."""
    out = copy.deepcopy(sc)
    for h in out["ground_truth_hazards"]:
        h["radius_m"] = float(radius_m)
    return out


def summarise(rows):
    feas = [r for r in rows if r["feasible"]]

    def count(rs, key):
        return sum(1 for r in rs if r[key])
    return {
        "n": len(rows), "feasible": len(feas),
        "matched_all": count(rows, "avoided_matched"), "matched_feasible": count(feas, "avoided_matched"),
        "vs_std_all": count(rows, "avoided_vs_std"), "vs_std_feasible": count(feas, "avoided_vs_std"),
        "unsolved_matched_ids": [r["id"] for r in rows if not r["avoided_matched"]],
    }


def run_radius(scenarios, radius_m, strategy, max_reflections):
    rows = []
    for sc in scenarios:
        sc_r = with_radius(sc, radius_m)
        origin = [sc["origin"]["lat"], sc["origin"]["lon"]]
        destination = [sc["destination"]["lat"], sc["destination"]["lon"]]
        base_km = calculate_route_osrm(origin, destination)["distance_m"] / 1000.0
        t0 = time.perf_counter()
        state = route_with_oracle_hazards(sc_r, strategy, max_reflections)
        ms = (time.perf_counter() - t0) * 1000.0
        coords = state["current_route"]["coordinates"]
        matched = evaluate_route(coords, sc_r["ground_truth_hazards"])
        vs_std = evaluate_route(coords, sc["ground_truth_hazards"])
        rows.append({
            "id": sc["id"], "radius_m": radius_m,
            "feasible": scenario_feasible(origin, destination, sc_r["ground_truth_hazards"]),
            "avoided_matched": matched["is_safe"], "avoided_vs_std": vs_std["is_safe"],
            "reflections": state["reflection_count"],
            "overhead_km": round(state["current_route"]["distance_m"] / 1000.0 - base_km, 3),
            "latency_ms": round(ms, 1),
        })
        print(f"  r={radius_m:>4.0f} #{sc['id']:>3} matched {'OK  ' if matched['is_safe'] else 'FAIL'} "
              f"vs_std {'OK  ' if vs_std['is_safe'] else 'FAIL'} {state['reflection_count']} reflection(s)")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", default="data/scenarios_v2.json")
    ap.add_argument("--radii", default="250,350,500", help="comma-separated radii in metres")
    ap.add_argument("--strategy", default="ring", choices=("ring", "perpendicular"))
    ap.add_argument("--max-reflections", type=int, default=settings.DEFAULT_MAX_REFLECTIONS)
    ap.add_argument("--out", required=True, help="new JSON file; an existing file is never overwritten")
    args = ap.parse_args()
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")
    radii = [float(x) for x in args.radii.split(",") if x.strip()]
    with open(args.scenarios, encoding="utf-8") as f:
        scenarios = json.load(f)

    result = {"scenarios_file": args.scenarios, "strategy": args.strategy,
              "max_reflections": args.max_reflections, "oracle": True, "radii": {}}
    for r in radii:
        rows = run_radius(scenarios, r, args.strategy, args.max_reflections)
        result["radii"][str(int(r))] = {"summary": summarise(rows), "per_scenario": rows}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print()
    for r, v in result["radii"].items():
        s = v["summary"]
        print(f"r={r:>4} m | matched {s['matched_all']}/{s['n']} (feasible {s['matched_feasible']}/{s['feasible']}) | "
              f"vs original radii {s['vs_std_all']}/{s['n']} | unsolved {s['unsolved_matched_ids']}")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
