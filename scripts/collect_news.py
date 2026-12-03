"""
Collects new Ho Chi Minh City flood articles from RSS feeds (RQ1 gap 2.5). No LLM, no Gemini quota.

Every run writes ONE new file, data/news_collected/collected_<YYYYMMDD-HHMM>.json, holding only
articles not seen before (not in data/news_candidates.json, not in any earlier collected file).
Existing files are never modified. The output is candidates for a human pass, not ground truth.

Usage:
  .venv/bin/python scripts/collect_news.py [--since-days 30] [--out-dir data/news_collected] [--outlets VnExpress,SGGP]
Cron (every 6 hours):
  0 */6 * * * cd <repo> && .venv/bin/python scripts/collect_news.py >> data/news_collected/collect.log 2>&1
"""
import argparse
import glob
import json
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.ingestion.news_collector import FEEDS, VN_TZ, Fetcher, collect, load_gazetteer_names

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCENARIO_FILES = ("data/scenarios_v2.json", "data/scenarios_heldout.json")


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since-days", type=int, default=30)
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "data", "news_collected"))
    ap.add_argument("--outlets", default="", help="comma-separated outlet names; default all")
    args = ap.parse_args()

    feeds = FEEDS
    if args.outlets:
        wanted = {o.strip().lower() for o in args.outlets.split(",")}
        feeds = [f for f in FEEDS if f["outlet"].lower() in wanted]

    known = _load(os.path.join(ROOT, "data", "news_candidates.json"))
    os.makedirs(args.out_dir, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(args.out_dir, "collected_*.json"))):
        known.extend(_load(path))
    used_streets = [
        h["street"]
        for rel in SCENARIO_FILES if os.path.exists(os.path.join(ROOT, rel))
        for sc in _load(os.path.join(ROOT, rel)) for h in sc["ground_truth_hazards"]
    ]

    now = datetime.now(VN_TZ)
    print(f"[{now:%Y-%m-%d %H:%M}] {len(feeds)} feed(s), window {args.since_days} day(s), "
          f"{len(known)} article(s) already known")
    found = collect(
        Fetcher(), feeds, load_gazetteer_names(), used_streets,
        seen_urls=[a["url"] for a in known], seen_titles=[a["title"] for a in known],
        since=now - timedelta(days=args.since_days),
    )
    if not found:
        print("No new HCMC flood article.")
        return
    stamp = now.strftime("%Y%m%d-%H%M")
    for i, cand in enumerate(found, 1):
        cand["id"] = f"A{stamp}-{i:02d}"
    out = os.path.join(args.out_dir, f"collected_{stamp}.json")
    if os.path.exists(out):
        sys.exit(f"{out} already exists; not overwriting")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(found, f, ensure_ascii=False, indent=2)
    print(f"Wrote {len(found)} candidate(s) to {out}")
    for c in found:
        print(f"  {c['id']} [{c['outlet']}] {c['published_date']} {c['title'][:70]} | streets: {', '.join(c['streets']) or '-'}")


if __name__ == "__main__":
    main()
