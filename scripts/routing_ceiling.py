"""
Routing ceiling: how many scenarios the Reasoning + Reflector pair can solve when Perception is perfect.

Perception is bypassed: the ground-truth hazards are handed to the pipeline as `avoid_points`, so any
scenario that still fails is a routing failure (or a modelling limit), not an extraction failure.
Each detour strategy is run through the real Reasoning and Reflector code, and the route is judged
against the same ground truth with `evaluate_route`. No LLM is called; OSRM must be running.

Usage:
  docker compose up -d osrm
  .venv/bin/python scripts/routing_ceiling.py --scenarios data/scenarios_v2.json \
      --out data/routing_ceiling_v2.json
Refuses to overwrite an existing --out file. OSRM's on-disk cache is switched off so latency is real.
"""
import argparse
import json
import os
import statistics
import sys
import time

os.environ["OSRM_CACHE_ENABLED"] = "0"
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.agents.reasoning import route_reasoning_agent
from app.agents.reflector import reflector_agent
from app.core.settings import settings
from app.services.evaluation import evaluate_route, scenario_feasible
from app.services.osrm_service import calculate_route_osrm

STRATEGIES = ("perpendicular", "ring")


def route_with_oracle_hazards(sc, strategy, max_reflections):
    """Reasoning -> Reflector loop with ground truth as avoid_points. Returns the final state."""
    origin = [sc["origin"]["lat"], sc["origin"]["lon"]]
    destination = [sc["destination"]["lat"], sc["destination"]["lon"]]
    state = {
        "scenario_id": sc["id"], "user_query": sc["user_query"], "news_context": sc["news_context"],
        "origin": origin, "destination": destination,
        "perceived_hazards": [], "avoid_points": [dict(h) for h in sc["ground_truth_hazards"]],
        "current_route": None, "reflection_count": 0, "max_reflections": max_reflections,
        "is_safe": False, "violations": [], "waypoints": [], "logs": [], "should_retry": False,
        "detours": {}, "history": [], "best_attempt": None, "perception_source": "oracle",
        "strict_perception": False, "detour_strategy": strategy,
    }
    while True:
        state = route_reasoning_agent(state)
        state = reflector_agent(state)
        if not state["should_retry"]:
            return state


def run_strategy(scenarios, strategy, max_reflections):
    rows = []
    for sc in scenarios:
        origin = [sc["origin"]["lat"], sc["origin"]["lon"]]
        destination = [sc["destination"]["lat"], sc["destination"]["lon"]]
        base_km = calculate_route_osrm(origin, destination)["distance_m"] / 1000.0
        t0 = time.perf_counter()
        state = route_with_oracle_hazards(sc, strategy, max_reflections)
        ms = (time.perf_counter() - t0) * 1000.0
        verdict = evaluate_route(state["current_route"]["coordinates"], sc["ground_truth_hazards"])
        rows.append({
            "id": sc["id"],
            "feasible": scenario_feasible(origin, destination, sc["ground_truth_hazards"]),
            "avoided": verdict["is_safe"],
            "min_margin_m": verdict["min_margin_m"],
            "reflections": state["reflection_count"],
            "overhead_km": round(state["current_route"]["distance_m"] / 1000.0 - base_km, 3),
            "latency_ms": round(ms, 1),
        })
        print(f"  [{strategy:13s}] #{sc['id']:>3} {'OK  ' if verdict['is_safe'] else 'FAIL'} "
              f"margin {verdict['min_margin_m']} m, {state['reflection_count']} reflection(s)")
    return rows


def summarise(rows):
    solved = [r for r in rows if r["avoided"]]
    lat = sorted(r["latency_ms"] for r in rows)
    return {
        "n": len(rows),
        "avoided": len(solved),
        "avoidance_rate_pct": round(100.0 * len(solved) / len(rows), 1) if rows else None,
        "mean_overhead_km_on_solved": round(statistics.mean(r["overhead_km"] for r in solved), 2) if solved else None,
        "mean_latency_ms": round(statistics.mean(lat), 1) if lat else None,
        "p95_latency_ms": lat[min(len(lat) - 1, int(0.95 * len(lat)))] if lat else None,
        "unsolved_ids": [r["id"] for r in rows if not r["avoided"]],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", default="data/scenarios_v2.json")
    ap.add_argument("--out", required=True, help="new JSON file; an existing file is never overwritten")
    ap.add_argument("--max-reflections", type=int, default=settings.DEFAULT_MAX_REFLECTIONS)
    args = ap.parse_args()
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")
    with open(args.scenarios, encoding="utf-8") as f:
        scenarios = json.load(f)

    result = {"scenarios_file": args.scenarios, "max_reflections": args.max_reflections,
              "osrm_cache": False, "strategies": {}}
    for strategy in STRATEGIES:
        rows = run_strategy(scenarios, strategy, args.max_reflections)
        result["strategies"][strategy] = {"summary": summarise(rows), "per_scenario": rows}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print()
    for strategy, v in result["strategies"].items():
        s = v["summary"]
        print(f"{strategy:13s} {s['avoided']}/{s['n']} ({s['avoidance_rate_pct']}%) | "
              f"overhead {s['mean_overhead_km_on_solved']} km | p95 {s['p95_latency_ms']} ms | unsolved {s['unsolved_ids']}")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
