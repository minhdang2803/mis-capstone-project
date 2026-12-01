"""
Builds scenarios on REAL origin-destination pairs (RQ1 gap 2.6) from data/real_pairs.json.

The flood events are kept from scenarios_v2.json (same news text, same ground truth); only the trip
changes. Comparing results on these scenarios with the v2 results therefore isolates one variable:
constructed trips (find_trip, either side of a zone) versus trips people actually make.

A pair x event becomes a scenario when
  * both endpoints lie outside every ground-truth zone of the event (otherwise it is unwinnable), and
  * the plain OSRM route of the trip enters at least one zone (otherwise it does not discriminate).
Each pair keeps at most --max-per-pair events, taken in v2 order so the choice is not tuned.
Pairs whose route meets no known event are reported: that is a finding about coverage, not an error.

Usage:
  copy data/real_pairs_template.json to data/real_pairs.json and fill 10-15 real trips, then
  .venv/bin/python scripts/build_real_pair_scenarios.py --pairs data/real_pairs.json \
      --out data/scenarios_real_pairs.json
Requires OSRM. Never calls Gemini. Refuses to overwrite --out.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.evaluation import evaluate_route, scenario_feasible

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HCMC_BBOX = (10.35, 106.35, 11.20, 107.05)
MAX_SNAP_M = 150.0


def check_pair(pair):
    """Problems with a filled-in pair, as messages (empty when the pair is usable)."""
    problems = []
    for end in ("origin", "destination"):
        p = pair.get(end) or {}
        lat, lon = p.get("lat"), p.get("lon")
        if not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)):
            problems.append(f"{end}: missing lat/lon")
        elif not (HCMC_BBOX[0] <= lat <= HCMC_BBOX[2] and HCMC_BBOX[1] <= lon <= HCMC_BBOX[3]):
            problems.append(f"{end}: ({lat}, {lon}) is outside Ho Chi Minh City (template value left in?)")
    return problems


def events_from(scenarios):
    """One event per distinct news text, in file order."""
    seen, events = set(), []
    for sc in scenarios:
        if sc["news_context"] in seen:
            continue
        seen.add(sc["news_context"])
        events.append(sc)
    return events


def build(pairs, events, route_fn, snap_fn, max_per_pair):
    """Returns (scenarios, report). route_fn(o, d) -> route dict; snap_fn(p) -> {point, snap_distance_m}."""
    scenarios, report = [], []
    for pair in pairs:
        problems = check_pair(pair)
        if problems:
            report.append({"pair_id": pair.get("id"), "status": "invalid", "problems": problems})
            continue
        o_raw = [pair["origin"]["lat"], pair["origin"]["lon"]]
        d_raw = [pair["destination"]["lat"], pair["destination"]["lon"]]
        o_snap, d_snap = snap_fn(o_raw), snap_fn(d_raw)
        if max(o_snap["snap_distance_m"], d_snap["snap_distance_m"]) > MAX_SNAP_M:
            report.append({"pair_id": pair["id"], "status": "invalid",
                           "problems": [f"an endpoint is more than {MAX_SNAP_M:.0f} m from a road"]})
            continue
        o, d = o_snap["point"], d_snap["point"]
        route = route_fn(o, d)
        matched = []
        for ev in events:
            gt = ev["ground_truth_hazards"]
            if not scenario_feasible(o, d, gt):
                continue
            verdict = evaluate_route(route["coordinates"], gt)
            if verdict["is_safe"]:
                continue
            matched.append((ev, verdict["violated"]))
            if len(matched) >= max_per_pair:
                break
        report.append({"pair_id": pair["id"], "status": "ok" if matched else "no_event_on_route",
                       "route_km": round(route["distance_m"] / 1000.0, 2), "events": [ev["id"] for ev, _ in matched]})
        for ev, violated in matched:
            scenarios.append({
                "title": f"[Cặp thật {pair['id']}] {ev['title']}",
                "user_query": f"Tìm đường từ {pair['origin'].get('name', 'điểm đi')} đến "
                              f"{pair['destination'].get('name', 'điểm đến')}, né các điểm ngập",
                "news_context": ev["news_context"],
                "source_type": ev.get("source_type", "news"),
                "source_url": ev.get("source_url"),
                "pair_id": pair["id"],
                "pair_purpose": pair.get("purpose"),
                "event_from_v2_id": ev["id"],
                "plain_route_violates": violated,
                "origin": {"name": pair["origin"].get("name", ""), "lat": o[0], "lon": o[1]},
                "destination": {"name": pair["destination"].get("name", ""), "lat": d[0], "lon": d[1]},
                "ground_truth_hazards": ev["ground_truth_hazards"],
            })
    return [{"id": i, **s} for i, s in enumerate(scenarios, 1)], report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", default=os.path.join(ROOT, "data", "real_pairs.json"))
    ap.add_argument("--events", default=os.path.join(ROOT, "data", "scenarios_v2.json"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-per-pair", type=int, default=3)
    args = ap.parse_args()
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")

    from app.services.osrm_service import calculate_route_osrm, snap_to_road

    with open(args.pairs, encoding="utf-8") as f:
        pairs = json.load(f)
    with open(args.events, encoding="utf-8") as f:
        events = events_from(json.load(f))
    scenarios, report = build(pairs, events, calculate_route_osrm, snap_to_road, args.max_per_pair)
    for r in report:
        print(f"  pair {r['pair_id']}: {r['status']}", r.get("problems") or f"{r.get('route_km')} km, events {r.get('events')}")
    if not scenarios:
        sys.exit("No scenario built; nothing written.")
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(scenarios, f, ensure_ascii=False, indent=2)
    print(f"{len(scenarios)} scenario(s) from {sum(r['status'] == 'ok' for r in report)} pair(s) -> {args.out}")


if __name__ == "__main__":
    main()
