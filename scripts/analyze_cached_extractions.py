"""
What did Perception extract, and is it backed by the text? Reads the Perception cache; no Gemini, no network.

For every scenario the script replays Perception against the cache (a dummy key, strict mode, geocoding stubbed),
so a cache miss stops the run. It then reports, over the cached extractions:
  1. how many hazards carry a depth (depth_cm) and the spread of severity labels: the inputs that a
     "light flooding" rule could use (the Reflector ignores them today; it reads only lat, lon and radius);
  2. how many extracted street names do NOT appear verbatim in the news text (accent- and case-insensitive,
     "đường" prefix ignored). That is a proxy for hallucinated names. It is not a verdict: a name can be abbreviated
     in the text and still be right, so the list is printed for a person to read.

Usage:
  .venv/bin/python scripts/analyze_cached_extractions.py --cache-dir .perception_cache_rq2 [--out data/rq3_cached_extractions.json]
Never overwrites --out.
"""
import argparse
import collections
import json
import os
import re
import statistics
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scenarios", default=os.path.join(ROOT, "data", "scenarios_v2.json"))
    ap.add_argument("--cache-dir", default=os.path.join(ROOT, ".perception_cache_rq2"))
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    if args.out and os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")

    from app.core.settings import settings
    settings.PERCEPTION_CACHE_ENABLED = True
    settings.PERCEPTION_CACHE_DIR = args.cache_dir
    settings.KB_ENABLED = False
    settings.GOOGLE_API_KEY = "cache-only"
    from app.agents import perception
    from app.services import knowledge_base as kb

    captured = {}
    real_load = perception.perception_cache.load

    def spy(model, prompt):
        out = real_load(model, prompt)
        captured["extraction"] = out
        return out

    perception.perception_cache.load = spy
    perception.geocode_street = lambda name, ward=None, district=None: {"street": name, "lat": 10.8, "lon": 106.7,
                                                                       "radius_m": 350.0}
    with open(args.scenarios, encoding="utf-8") as f:
        scenarios = json.load(f)

    rows, severities, depths = [], collections.Counter(), []
    for sc in scenarios:
        captured.clear()
        state = {"scenario_id": sc["id"], "user_query": "", "news_context": sc["news_context"], "origin": [], "destination": [],
                 "perceived_hazards": [], "avoid_points": [], "current_route": None, "reflection_count": 0,
                 "max_reflections": 2, "is_safe": False, "violations": [], "waypoints": [], "logs": [], "should_retry": False,
                 "detours": {}, "history": [], "best_attempt": None, "perception_source": "none", "strict_perception": True,
                 "detour_strategy": "ring"}
        perception.traffic_perception_agent(state)
        extraction = captured.get("extraction")
        if extraction is None:
            sys.exit(f"scenario {sc['id']}: not in the cache; stop")
        text_key = kb.fold_key(sc["news_context"])
        for h in extraction["hazards"]:
            key = kb.fold_key(h["street"])
            in_text = re.search(rf"(?<!\w){re.escape(key)}(?!\w)", text_key) is not None
            severities[h.get("severity") or "(none)"] += 1
            if h.get("depth_cm") is not None:
                depths.append(float(h["depth_cm"]))
            rows.append({"scenario_id": sc["id"], "street": h["street"], "street_in_text": in_text,
                         "depth_cm": h.get("depth_cm"), "severity": h.get("severity")})
    n = len(rows)
    not_in_text = [r for r in rows if not r["street_in_text"]]
    light = [r for r in rows if r["severity"] and re.search(r"(?<!\w)nhe(?!\w)", kb.fold_key(r["severity"]))]
    res = {"hazards": n, "with_depth": len(depths), "median_depth_cm": statistics.median(depths) if depths else None,
           "severity_counts": dict(severities), "labelled_light": len(light),
           "street_not_verbatim_in_text": len(not_in_text), "not_verbatim_rows": not_in_text, "rows": rows}
    print(f"{n} cached hazards over {len(scenarios)} scenarios")
    print(f"  with a depth: {len(depths)}/{n}" + (f", median {res['median_depth_cm']} cm" if depths else ""))
    print("  severity labels:", dict(severities.most_common()))
    print(f"  labelled light ('nhẹ'): {len(light)}/{n}")
    print(f"  street not verbatim in the text: {len(not_in_text)}/{n} (read them; abbreviations are not errors)")
    for r in not_in_text:
        print(f"    scenario {r['scenario_id']}: {r['street']}")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
        print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
