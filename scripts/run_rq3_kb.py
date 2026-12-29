"""
RQ3 preliminary experiments that need neither Gemini nor OSRM (docs/thi_nghiem/RQ3_KB_DESIGN.md, section 5).

  hitrate   E1b  How often would the KB answer a query? Leave-one-event-out: the KB holds the reviewed hazards
                 (ground truth) of every OTHER event, and the query's streets come from the rule extractor.
                 Also reports the self-seeded rate (the query's own event included), which is an upper bound.
  expiry    E3   Fake-clock check of the realtime mode: a report is invisible before approval, visible right
                 after, and gone after its TTL; plus how many hazards of OTHER scenarios fall inside a
                 scenario's corridor when the KB is busy (false avoidance).

E1 (latency hit vs miss) and E4 (35/42 regression) need OSRM, so they run on the home machine:
  docker compose up -d osrm
  .venv/bin/python scripts/kb_build.py --out .knowledge_base/kb_seed.jsonl
  KB_ENABLED=true KB_PATH=.knowledge_base/kb_seed.jsonl PERCEPTION_CACHE_ENABLED=true \\
    PERCEPTION_CACHE_DIR=.perception_cache_rq2 .venv/bin/python tests/run_rq1_experiment.py \\
    --scenarios data/scenarios_v2.json --systems B1_OSRM,PROPOSED --max-reflections 2 --out data/results_rq3_c2.csv
and compare with data/results_rq2c_k2.csv (budget 2, warm cache, 35/42). Gemini is not called on a KB hit.

Usage:
  .venv/bin/python scripts/run_rq3_kb.py hitrate --out data/rq3_e1b_hitrate.json
  .venv/bin/python scripts/run_rq3_kb.py expiry --margin-m 1000 --out data/rq3_e3_expiry.json
Never overwrites an existing --out file. Numbers are preliminary and say nothing about quality.
"""
import argparse
import json
import os
import statistics
import sys
import time
from datetime import datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from app.core.settings import settings  # noqa: E402
from app.services import knowledge_base as kb  # noqa: E402

T0 = datetime(2026, 12, 14, 8, 0, tzinfo=timezone.utc)


def load_scenarios(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def event_keys(scenarios, candidates_path):
    """Event of a scenario: the collector's event_group when its source URL is a known candidate, else its URL."""
    groups = {}
    if os.path.exists(candidates_path):
        with open(candidates_path, encoding="utf-8") as f:
            groups = {c["url"]: c["event_group"] for c in json.load(f)}
    return {sc["id"]: groups.get(sc.get("source_url"), sc.get("source_url") or f"scenario-{sc['id']}")
            for sc in scenarios}


def kb_from_ground_truth(scenarios, only=None):
    """In-memory KB (never saved) with one approved entry per ground-truth hazard."""
    base = kb.KnowledgeBase(os.path.join("/nonexistent", "kb.jsonl"))
    for sc in scenarios:
        if only is not None and sc["id"] not in only:
            continue
        for h in sc.get("ground_truth_hazards") or []:
            e = base.add_pending(h, T0.isoformat(), source_url=sc.get("source_url"))
            base.approve(e.id, "experiment-seed", 2, T0)
    return base


def hitrate(args):
    scenarios = load_scenarios(args.scenarios)
    events = event_keys(scenarios, args.candidates)
    rows = []
    for sc in scenarios:
        streets = kb.extract_query_streets(sc["news_context"])
        others = {s["id"] for s in scenarios if events[s["id"]] != events[sc["id"]]}
        loeo = kb_from_ground_truth(scenarios, only=others).lookup(streets, T0)
        selfseed = kb_from_ground_truth(scenarios).lookup(streets, T0)
        rows.append({"scenario_id": sc["id"], "event": events[sc["id"]], "rule_streets": streets,
                     "hit_leave_one_event_out": loeo.hit, "hit_self_seeded": selfseed.hit,
                     "reason": "no_street_found" if not streets else ("hit" if loeo.hit else "street_not_in_kb"),
                     "missing_streets": loeo.missing})
    n = len(rows)
    res = {"n": n, "distinct_events": len(set(events.values())),
           "hit_leave_one_event_out": sum(r["hit_leave_one_event_out"] for r in rows),
           "hit_self_seeded": sum(r["hit_self_seeded"] for r in rows),
           "no_street_found": sum(1 for r in rows if r["reason"] == "no_street_found"), "rows": rows}
    print(f"E1b over {n} scenarios, {res['distinct_events']} events")
    print(f"  self-seeded (upper bound): {res['hit_self_seeded']}/{n}")
    print(f"  leave-one-event-out:       {res['hit_leave_one_event_out']}/{n}")
    print(f"  rule extractor found no street: {res['no_street_found']}/{n}")
    return res


def expiry(args):
    scenarios = [s for s in load_scenarios(args.scenarios) if s.get("ground_truth_hazards")]
    approve_delay = timedelta(seconds=30)
    ttl = timedelta(hours=settings.KB_TTL_DEFAULT_H)
    rows = []
    allbase = kb_from_ground_truth(scenarios)
    for sc in scenarios:
        o = (sc["origin"]["lat"], sc["origin"]["lon"])
        d = (sc["destination"]["lat"], sc["destination"]["lon"])
        gt = {kb.fold_key(h["street"]) for h in sc["ground_truth_hazards"]}
        base = kb.KnowledgeBase(os.path.join("/nonexistent", "kb.jsonl"))
        entries = [base.add_pending(h, T0.isoformat()) for h in sc["ground_truth_hazards"]]
        before = base.near(o, d, T0 + approve_delay - timedelta(seconds=1), args.margin_m)
        t = time.perf_counter()
        for e in entries:
            base.approve(e.id, "experiment-seed", 2, T0 + approve_delay)
        got = base.near(o, d, T0 + approve_delay, args.margin_m)
        lag_ms = (time.perf_counter() - t) * 1000
        after_ttl = base.near(o, d, T0 + ttl + timedelta(seconds=1), args.margin_m)
        busy = {kb.fold_key(h["street"]) for h in allbase.near(o, d, T0, args.margin_m)}
        rows.append({"scenario_id": sc["id"], "gt_hazards": len(gt), "visible_before_approval": len(before),
                     "returned_after_approval": len({kb.fold_key(h['street']) for h in got} & gt),
                     "visible_after_ttl": len(after_ttl), "approve_to_visible_ms": round(lag_ms, 3),
                     "extra_hazards_when_kb_is_busy": len(busy - gt)})
    n = len(rows)
    extras = [r["extra_hazards_when_kb_is_busy"] for r in rows]
    res = {"n": n, "margin_m": args.margin_m, "ttl_hours": settings.KB_TTL_DEFAULT_H,
           "invisible_before_approval": sum(1 for r in rows if r["visible_before_approval"] == 0),
           "gt_hazards_total": sum(r["gt_hazards"] for r in rows),
           "gt_hazards_returned_after_approval": sum(r["returned_after_approval"] for r in rows),
           "gone_after_ttl": sum(1 for r in rows if r["visible_after_ttl"] == 0),
           "median_approve_to_visible_ms": round(statistics.median(r["approve_to_visible_ms"] for r in rows), 3),
           "extras_median": statistics.median(extras), "extras_max": max(extras),
           "scenarios_with_extras": sum(1 for x in extras if x), "rows": rows}
    print(f"E3 over {n} scenarios, corridor margin {args.margin_m:.0f} m, TTL {res['ttl_hours']} h (fake clock)")
    print(f"  invisible before approval: {res['invisible_before_approval']}/{n}")
    print(f"  ground-truth hazards returned after approval: {res['gt_hazards_returned_after_approval']}/{res['gt_hazards_total']}")
    print(f"  gone after the TTL: {res['gone_after_ttl']}/{n}")
    print(f"  in-process approve-to-visible, median: {res['median_approve_to_visible_ms']} ms (by construction; "
          "a deployed system adds storage and the review delay)")
    print(f"  false avoidance when the KB holds every scenario's hazards: {res['scenarios_with_extras']}/{n} scenarios "
          f"get extra hazards (median {res['extras_median']}, max {res['extras_max']})")
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("experiment", choices=("hitrate", "expiry"))
    ap.add_argument("--scenarios", default=os.path.join(ROOT, "data", "scenarios_v2.json"))
    ap.add_argument("--candidates", default=os.path.join(ROOT, "data", "news_candidates.json"))
    ap.add_argument("--margin-m", type=float, default=1000.0)
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    if args.out and os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")
    res = hitrate(args) if args.experiment == "hitrate" else expiry(args)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
        print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
