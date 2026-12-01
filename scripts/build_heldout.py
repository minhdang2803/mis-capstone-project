"""
Builds the held-out scenario set (data/scenarios_heldout.json) from sources scenarios_v2.json never used.

  * news scenarios: articles in data/news_candidates.json none of whose streets appear in a v2 ground truth
  * synthetic scenarios: blackspots in data/hcmc_flood_blackspots.json whose street is in no v2 ground truth
    (templated text, source_type "synthetic", exactly as scripts/generate_scenarios.py builds them)
  * in both, no hazard zone may touch a v2 hazard zone (edge gap >= --min-gap-m): a different street
    name is not a different place, and the 2026-12-01 first build had 7 of 20 zones overlapping v2

Only builds and validates; it never calls Gemini and never runs the benchmark. The set may be run
ONCE, on the frozen system (git tag rq1-frozen). Do not edit the system after looking at its results.

Usage: .venv/bin/python scripts/build_heldout.py --out data/scenarios_heldout.json [--target 20] [--seed heldout]
Requires OSRM (docker compose up -d osrm). Refuses to overwrite an existing --out.
"""
import argparse
import json
import os
import random
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.dirname(__file__))

import build_scenarios_from_news as news_builder
import generate_scenarios as synth_builder
import validate_scenarios
from app.core.geometry import haversine_distance
from app.services.evaluation import normalize_name

ROOT = news_builder.ROOT


def used_streets(path):
    with open(path, encoding="utf-8") as f:
        return {normalize_name(h["street"]) for sc in json.load(f) for h in sc["ground_truth_hazards"]}


def used_zones(path):
    with open(path, encoding="utf-8") as f:
        return [h for sc in json.load(f) for h in sc["ground_truth_hazards"]]


def touches(h, zones, min_gap_m):
    """True when zone h comes within min_gap_m of any zone in `zones` (edge to edge)."""
    return any(
        haversine_distance(h["lat"], h["lon"], z["lat"], z["lon"]) - h["radius_m"] - z["radius_m"] < min_gap_m
        for z in zones
    )


def overlaps(street, used):
    n = normalize_name(street)
    return any(n == u or n in u or u in n for u in used)


def build_news(used, zones, min_gap_m, review_set, seed):
    with open(os.path.join(ROOT, "data", "news_candidates.json"), encoding="utf-8") as f:
        articles = json.load(f)
    fresh = [a for a in articles if not any(overlaps(s, used) for s in a["streets"])]
    groups = {}
    for a in fresh:
        groups.setdefault(a["event_group"], []).append(a)
    scenarios, dropped = [], []
    for _, items in sorted(groups.items()):
        art = max(items, key=lambda a: (a["year"] >= 2022, len(a["streets"]), a["year"]))
        named = [s for s in art["streets"] if news_builder.street_in_text(s, art["excerpt"])]
        gt = [h for h in (news_builder.resolve_hazard(s, review_set) for s in named) if h]
        if not gt or any(overlaps(h["street"], used) for h in gt):
            dropped.append((art["id"], "no usable or unused street"))
            continue
        if any(touches(h, zones, min_gap_m) for h in gt):
            dropped.append((art["id"], "a hazard zone touches a v2 zone"))
            continue
        trip = news_builder.find_trip(gt, random.Random(f"{seed}-{art['id']}"))
        if trip is None:
            dropped.append((art["id"], "no discriminating trip"))
            continue
        o, d, _ = trip
        target = gt[0]["street"]
        scenarios.append({
            "title": f"{art['title']} ({art['published_date']})",
            "user_query": f"Chỉ đường đi qua khu vực {target} và né các điểm ngập",
            "news_context": art["excerpt"], "source_type": "news", "source_url": art["url"],
            "source_outlet": art["outlet"], "published_date": art["published_date"],
            "event_date": art["event_date"], "news_candidate_id": art["id"], "excerpt_verified": False,
            "needs_review": any(h["_needs_review"] for h in gt),
            "origin": {"name": f"Điểm đi gần {target}", "lat": o[0], "lon": o[1]},
            "destination": {"name": f"Điểm đến sau {target}", "lat": d[0], "lon": d[1]},
            "ground_truth_hazards": news_builder.clean_hazards(gt),
        })
    return scenarios, dropped


def build_synthetic(used, zones, min_gap_m, count, seed):
    with open(os.path.join(ROOT, "data", "hcmc_flood_blackspots.json"), encoding="utf-8") as f:
        spots = json.load(f)["blackspots"]
    pool = [s for s in spots if not overlaps(s["street"], used) and not touches(s, zones, min_gap_m)]
    rng = random.Random(seed)
    rng.shuffle(pool)
    out = []
    for spot in pool:
        if len(out) >= count:
            break
        sc = synth_builder.build_scenario(spot, rng, 0)
        if sc:
            out.append(sc)
    return out, len(pool)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--target", type=int, default=20)
    ap.add_argument("--seed", default="heldout")
    ap.add_argument("--reference", default=os.path.join(ROOT, "data", "scenarios_v2.json"))
    ap.add_argument("--min-gap-m", type=float, default=0.0, help="minimum edge gap to every v2 hazard zone")
    args = ap.parse_args()
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")

    used = used_streets(args.reference)
    zones = used_zones(args.reference)
    review_set = news_builder.load_review_set()
    news, news_dropped = build_news(used, zones, args.min_gap_m, review_set, args.seed)
    news = news[: args.target]
    synth, pool = build_synthetic(used, zones, args.min_gap_m, args.target - len(news), args.seed)
    combined = news + synth
    combined = [{"id": i, **{k: v for k, v in sc.items() if k != "id"}} for i, sc in enumerate(combined, 1)]
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(combined, f, ensure_ascii=False, indent=2)
    print(f"news {len(news)} (dropped {len(news_dropped)}) + synthetic {len(synth)} (pool {pool} unused blackspots) "
          f"= {len(combined)} -> {args.out}")
    for d in news_dropped:
        print("  DROPPED news", d)
    _, errors, warnings = validate_scenarios.validate(args.out)
    print(f"validate: {len(errors)} error(s), {len(warnings)} warning(s)")
    for e in errors:
        print("  ERROR  ", e)
    for w in warnings:
        print("  WARNING", w)


if __name__ == "__main__":
    main()
