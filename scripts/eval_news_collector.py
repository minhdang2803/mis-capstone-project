"""
Measures the news collector against the 41 hand-checked articles in data/news_candidates.json.

Every one of them is a real Ho Chi Minh City flood report, so:
  * article recall  = share the collector's filters accept (it should accept all of them)
  * street recall   = share of hand-listed streets the rule extractor also finds
  * street precision= share of extracted streets that are on the hand list
The feed step is skipped (old articles are no longer in any RSS feed); each page is fetched directly
with the same polite fetcher. Pages that are gone are reported, not counted. No LLM is called.

Usage: .venv/bin/python scripts/eval_news_collector.py --out data/news_collector_eval.json
"""
import argparse
import json
import os
import sys
from datetime import datetime

import requests

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.ingestion.news_collector import VN_TZ, Fetcher, build_candidate, fold, load_gazetteer_names, parse_article

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")
    with open(os.path.join(ROOT, "data", "news_candidates.json"), encoding="utf-8") as f:
        known = json.load(f)

    fetcher, gazetteer = Fetcher(), load_gazetteer_names()
    rows = []
    for a in known:
        row = {"id": a["id"], "outlet": a["outlet"], "url": a["url"], "hand_streets": a["streets"]}
        try:
            article = parse_article(fetcher.get(a["url"]).decode("utf-8", "replace"))
        except (requests.RequestException, PermissionError, OSError) as e:
            row["status"] = f"unreachable: {type(e).__name__}"
            rows.append(row)
            print(f"  {a['id']} unreachable ({e})")
            continue
        if len(article["paragraphs"]) < 2:
            row["status"] = "unparsed: page has no article paragraphs"
            rows.append(row)
            print(f"  {a['id']} unparsed")
            continue
        published = datetime.strptime(a["event_date"], "%Y-%m-%d").replace(tzinfo=VN_TZ)
        item = {"title": a["title"], "link": a["url"], "summary": "", "published": published}
        cand = build_candidate(item, a["outlet"], article, gazetteer, [])
        row["status"] = "accepted" if cand else "rejected"
        if cand:
            hand = {fold(s) for s in a["streets"]}
            got = {fold(s) for s in cand["streets"]}
            row.update({
                "extracted_streets": cand["streets"],
                "streets_found": len(hand & got),
                "streets_extracted": len(got),
                "review_hints": cand["review_hints"],
            })
        rows.append(row)
        print(f"  {a['id']} {row['status']:8s} hand={a['streets']} got={row.get('extracted_streets')}")

    reached = [r for r in rows if r["status"] in ("accepted", "rejected")]
    accepted = [r for r in reached if r["status"] == "accepted"]
    hand_total = sum(len(r["hand_streets"]) for r in accepted)
    found = sum(r["streets_found"] for r in accepted)
    extracted = sum(r["streets_extracted"] for r in accepted)
    summary = {
        "articles": len(rows),
        "reachable": len(reached),
        "accepted": len(accepted),
        "article_recall": round(len(accepted) / len(reached), 3) if reached else None,
        "street_recall": round(found / hand_total, 3) if hand_total else None,
        "street_precision": round(found / extracted, 3) if extracted else None,
        "rejected_ids": [r["id"] for r in reached if r["status"] == "rejected"],
        "unreachable_ids": [r["id"] for r in rows if r["status"] not in ("accepted", "rejected")],
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "per_article": rows}, f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
