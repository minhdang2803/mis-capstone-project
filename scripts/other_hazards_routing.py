"""
Does the routing layer work for incidents other than flooding, and does OSRM respect one-way streets?
(thầy's comment 4: "only flooding; other traffic problems; route constraints"). No LLM; OSRM must be running.

Part 1, incident cases (SYNTHETIC, routing layer only). For N scenarios picked with a fixed seed from the bench, the
shortest OSRM route is computed and an incident zone is placed on it at 50% of its length, alternating
  accident   radius 150 m   (assumption)
  closure    radius 250 m   (assumption: road closed or under works)
The zone is handed to Reasoning + Reflector as ground truth (Perception is bypassed, like scripts/routing_ceiling.py),
and the final route is judged with evaluate_route. This shows that the Reflector treats any zone alike; it says
nothing about whether Perception can read accident or closure news.

Part 2, one-way check. For every scenario the route A->B and B->A are compared. If their lengths differ, directional
constraints (one-way streets) are active in the OSRM data.

Usage:
  docker compose up -d osrm
  .venv/bin/python scripts/other_hazards_routing.py --scenarios data/scenarios_v2.json --n 10 \
      --out data/other_hazards_routing_20261215.json
Refuses to overwrite an existing --out. OSRM's on-disk cache is switched off. It does not touch app/.
"""
import argparse
import json
import os
import random
import sys

os.environ["OSRM_CACHE_ENABLED"] = "0"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
sys.path.insert(0, HERE)

from routing_ceiling import route_with_oracle_hazards  # noqa: E402
from app.core.geometry import haversine_distance  # noqa: E402
from app.core.settings import settings  # noqa: E402
from app.services.evaluation import evaluate_route, scenario_feasible  # noqa: E402
from app.services.osrm_service import calculate_route_osrm  # noqa: E402

CAUSES = (("accident", 150.0), ("closure", 250.0))
MIN_ROUTE_M = 2000.0


def point_at_fraction(coords, fraction):
    """[lat, lon] on the polyline `coords` at `fraction` (0 to 1) of its length."""
    if not coords:
        raise ValueError("empty polyline")
    if len(coords) == 1:
        return list(coords[0])
    seg = [haversine_distance(a[0], a[1], b[0], b[1]) for a, b in zip(coords, coords[1:])]
    target = max(0.0, min(1.0, fraction)) * sum(seg)
    run = 0.0
    for (a, b), d in zip(zip(coords, coords[1:]), seg):
        if run + d >= target and d > 0:
            t = (target - run) / d
            return [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]
        run += d
    return list(coords[-1])


def incident_scenario(sc, base_route, cause, radius_m):
    lat, lon = point_at_fraction(base_route["coordinates"], 0.5)
    return {
        "id": f"inc{sc['id']}", "source_id": sc["id"], "user_query": "", "news_context": "",
        "origin": sc["origin"], "destination": sc["destination"], "cause": cause,
        "ground_truth_hazards": [{"street": f"su co tong hop ({cause})", "lat": round(lat, 6), "lon": round(lon, 6),
                                  "radius_m": radius_m, "cause": cause}],
    }


def run_incidents(scenarios, n, seed, strategy, max_reflections):
    rng = random.Random(seed)
    order = list(scenarios)
    rng.shuffle(order)
    rows, k = [], 0
    for sc in order:
        if len(rows) >= n:
            break
        origin = [sc["origin"]["lat"], sc["origin"]["lon"]]
        destination = [sc["destination"]["lat"], sc["destination"]["lon"]]
        base = calculate_route_osrm(origin, destination)
        if base["distance_m"] < MIN_ROUTE_M:
            continue
        cause, radius = CAUSES[k % len(CAUSES)]
        k += 1
        inc = incident_scenario(sc, base, cause, radius)
        gt = inc["ground_truth_hazards"]
        base_hit = not evaluate_route(base["coordinates"], gt)["is_safe"]
        state = route_with_oracle_hazards(inc, strategy, max_reflections)
        verdict = evaluate_route(state["current_route"]["coordinates"], gt)
        rows.append({
            "source_id": sc["id"], "cause": cause, "radius_m": radius,
            "feasible": scenario_feasible(origin, destination, gt),
            "shortest_route_hits_zone": base_hit,
            "avoided": verdict["is_safe"], "min_margin_m": verdict["min_margin_m"],
            "reflections": state["reflection_count"],
            "overhead_km": round((state["current_route"]["distance_m"] - base["distance_m"]) / 1000.0, 3),
        })
        print(f"  #{sc['id']:>3} {cause:8s} {'OK  ' if verdict['is_safe'] else 'FAIL'} "
              f"{state['reflection_count']} reflection(s), +{rows[-1]['overhead_km']} km")
    return rows


def run_oneway(scenarios):
    rows = []
    for sc in scenarios:
        a = [sc["origin"]["lat"], sc["origin"]["lon"]]
        b = [sc["destination"]["lat"], sc["destination"]["lon"]]
        fwd = calculate_route_osrm(a, b)["distance_m"]
        back = calculate_route_osrm(b, a)["distance_m"]
        rows.append({"id": sc["id"], "a_to_b_m": fwd, "b_to_a_m": back, "diff_m": round(abs(fwd - back), 1)})
    return rows


def summarise_incidents(rows):
    feas = [r for r in rows if r["feasible"]]
    return {"n": len(rows), "feasible": len(feas),
            "shortest_route_hits_zone": sum(1 for r in rows if r["shortest_route_hits_zone"]),
            "avoided": sum(1 for r in rows if r["avoided"]),
            "avoided_feasible": sum(1 for r in feas if r["avoided"]),
            "unsolved_source_ids": [r["source_id"] for r in rows if not r["avoided"]]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", default="data/scenarios_v2.json")
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--seed", type=int, default=20261215)
    ap.add_argument("--strategy", default="ring", choices=("ring", "perpendicular"))
    ap.add_argument("--max-reflections", type=int, default=settings.DEFAULT_MAX_REFLECTIONS)
    ap.add_argument("--out", required=True, help="new JSON file; an existing file is never overwritten")
    args = ap.parse_args()
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")
    with open(args.scenarios, encoding="utf-8") as f:
        scenarios = json.load(f)

    print("Part 1: synthetic incident zones on the shortest route")
    rows = run_incidents(scenarios, args.n, args.seed, args.strategy, args.max_reflections)
    print("Part 2: A->B versus B->A route length")
    oneway = run_oneway(scenarios)
    differ = [r for r in oneway if r["diff_m"] > 50]
    result = {"scenarios_file": args.scenarios, "seed": args.seed, "strategy": args.strategy,
              "max_reflections": args.max_reflections, "synthetic": True,
              "assumed_radii_m": dict(CAUSES), "incidents": {"summary": summarise_incidents(rows), "per_case": rows},
              "oneway": {"n": len(oneway), "lengths_differ_by_over_50m": len(differ),
                         "max_diff_m": max((r["diff_m"] for r in oneway), default=0.0), "per_scenario": oneway}}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    s = result["incidents"]["summary"]
    print(f"\nIncidents: avoided {s['avoided']}/{s['n']} (feasible {s['avoided_feasible']}/{s['feasible']}), "
          f"shortest route hit the zone in {s['shortest_route_hits_zone']}/{s['n']}, unsolved {s['unsolved_source_ids']}")
    print(f"One-way: A->B and B->A differ by more than 50 m in {len(differ)}/{len(oneway)} scenarios "
          f"(max {result['oneway']['max_diff_m']} m)")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
