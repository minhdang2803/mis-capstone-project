"""
Seed a knowledge-base file for the RQ3 experiments from the Perception cache (no Gemini calls).

For each scenario it runs Perception with the cache on and `strict` mode, so a cache miss stops the run
instead of calling Gemini, then stores the hazards Perception produced as KB entries. Geocoding of streets
outside the gazetteer goes to Nominatim/Photon, so run this on a machine with internet (the home Mac).

Entries are approved with reviewer "experiment-seed": that is an experiment shortcut for the review step,
not a human review. Say so wherever the numbers are reported.

Usage:
  .venv/bin/python scripts/kb_build.py --scenarios data/scenarios_v2.json --cache-dir .perception_cache_rq2 \\
      --out .knowledge_base/kb_seed.jsonl
posted_at defaults to now, and entries live for the configured TTL (6 h for rain), so seed right before the run.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scenarios", default=os.path.join(ROOT, "data", "scenarios_v2.json"))
    ap.add_argument("--cache-dir", default=os.path.join(ROOT, ".perception_cache_rq2"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--posted-at", default="", help="ISO time; default now (UTC)")
    args = ap.parse_args()
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")
    if not os.path.isdir(args.cache_dir):
        sys.exit(f"{args.cache_dir} is not a directory")

    from app.core.settings import settings
    settings.PERCEPTION_CACHE_ENABLED = True
    settings.PERCEPTION_CACHE_DIR = args.cache_dir
    settings.KB_ENABLED = False                       # Perception must not read the KB while we build it
    settings.GOOGLE_API_KEY = "cache-only"            # a dummy key: a cache miss fails (strict) rather than spending quota
    from app.agents.perception import traffic_perception_agent
    from app.services import knowledge_base as kb

    now = datetime.now(timezone.utc)
    posted = args.posted_at or now.isoformat()
    with open(args.scenarios, encoding="utf-8") as f:
        scenarios = json.load(f)
    base = kb.KnowledgeBase(args.out)
    rejected = []
    for sc in scenarios:
        state = {"scenario_id": sc["id"], "user_query": sc["user_query"], "news_context": sc["news_context"],
                 "origin": [], "destination": [], "perceived_hazards": [], "avoid_points": [], "current_route": None,
                 "reflection_count": 0, "max_reflections": 2, "is_safe": False, "violations": [], "waypoints": [],
                 "logs": [], "should_retry": False, "detours": {}, "history": [], "best_attempt": None,
                 "perception_source": "none", "strict_perception": True, "detour_strategy": "ring"}
        out = traffic_perception_agent(state)
        if out["perception_source"] != "gemini":      # "gemini" also covers a cache hit
            sys.exit(f"scenario {sc['id']}: perception_source={out['perception_source']}; stop, the cache is incomplete")
        stored = 0
        for h in out["avoid_points"]:
            try:
                e = base.add_pending(h, posted, source_url=sc.get("source_url"), excerpt=(sc["news_context"] or "")[:200],
                                     source_text=sc["news_context"])
            except kb.KBValidationError as err:
                rejected.append((sc["id"], h["street"], err.problems))
                continue
            base.approve(e.id, "experiment-seed", 2, now)
            stored += 1
        print(f"scenario {sc['id']}: {stored}/{len(out['avoid_points'])} hazards stored", flush=True)
    base.save()
    print(f"wrote {args.out}: {len(base.entries)} entries, {len(rejected)} rejected by the ingest checks")
    for sid, street, problems in rejected:
        print(f"  rejected scenario {sid}: {street} ({'; '.join(problems)})")


if __name__ == "__main__":
    main()
