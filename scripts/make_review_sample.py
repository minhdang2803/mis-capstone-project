"""
Build the sheet for a second reviewer of the scenario data (thesis limitation 6.3: only the author reviewed).

Draws a stratified sample of scenarios with a fixed seed and writes two files:
  * a reviewer sheet (CSV): the article excerpt and link, and EMPTY columns. It must not carry the origin or destination:
    the scenario builder named those points after the author's hazard streets, so they would give the answer away.
    Step 1 is blind: the reviewer lists the flooded streets they find in the text before seeing the author's list.
    Step 2 (second file) shows the author's hazards, and the reviewer marks each as right, wrong or unclear.
  * an answer key (CSV) kept by the author: scenario id and the author's hazards. Do not give it to the reviewer.

Stratified by number of hazards (1, 2, 3 or more) so that single-street and multi-zone scenarios are both covered.

Usage:
  .venv/bin/python scripts/make_review_sample.py --n 12 --out-prefix docs/review/review_20261215
Never overwrites existing files.
"""
import argparse
import csv
import json
import os
import random
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def strata(sc):
    k = len(sc["ground_truth_hazards"])
    return "1" if k == 1 else ("2" if k == 2 else "3+")


def draw(scenarios, n, seed):
    rng = random.Random(seed)
    groups = {}
    for sc in scenarios:
        groups.setdefault(strata(sc), []).append(sc)
    total = len(scenarios)
    quota = {g: max(1, round(n * len(v) / total)) for g, v in groups.items()}
    while sum(quota.values()) > n:                      # trim the largest stratum until the total fits
        quota[max(quota, key=quota.get)] -= 1
    while sum(quota.values()) < n:
        quota[max(groups, key=lambda g: len(groups[g]) - quota[g])] += 1
    picked = []
    for g, v in sorted(groups.items()):
        picked += rng.sample(v, min(quota[g], len(v)))
    rng.shuffle(picked)
    return picked


def write_new(path, header, rows):
    if os.path.exists(path):
        sys.exit(f"{path} already exists; choose a new --out-prefix")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:      # utf-8-sig so Excel shows Vietnamese correctly
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scenarios", default=os.path.join(ROOT, "data", "scenarios_v2.json"))
    ap.add_argument("--n", type=int, default=12)
    ap.add_argument("--seed", type=int, default=20261214)
    ap.add_argument("--out-prefix", required=True)
    args = ap.parse_args()
    with open(args.scenarios, encoding="utf-8") as f:
        scenarios = json.load(f)
    picked = draw(scenarios, args.n, args.seed)
    existing = [p for p in (f"{args.out_prefix}_{s}.csv" for s in ("step1_blind", "step2_verify", "ANSWER_KEY_author_only"))
                if os.path.exists(p)]
    if existing:                                  # check all three first, so a clash never leaves a half-written set
        sys.exit(f"{', '.join(existing)} already exists; choose a new --out-prefix")

    write_new(f"{args.out_prefix}_step1_blind.csv",
              ["scenario_id", "article_link", "excerpt",
               "STEP 1: flooded streets you find in the text (list them)", "your notes"],
              [[sc["id"], sc.get("source_url", ""), sc["news_context"], "", ""] for sc in picked])
    write_new(f"{args.out_prefix}_step2_verify.csv",
              ["scenario_id", "street", "lat", "lon", "radius_m", "map link",
               "STEP 2: is this a flooded place described in the article? (right / wrong / unclear)",
               "is the pin on that street? (yes / no / unclear)", "your notes"],
              [[sc["id"], h["street"], h["lat"], h["lon"], h.get("radius_m", ""),
                f"https://www.google.com/maps?q={h['lat']},{h['lon']}", "", "", ""]
               for sc in picked for h in sc["ground_truth_hazards"]])
    write_new(f"{args.out_prefix}_ANSWER_KEY_author_only.csv", ["scenario_id", "stratum", "author_streets"],
              [[sc["id"], strata(sc), "|".join(h["street"] for h in sc["ground_truth_hazards"])] for sc in picked])
    print(f"{len(picked)} scenarios: " + ", ".join(sorted(str(sc['id']) for sc in picked)))
    print("Give the reviewer step1 first, then step2. Keep the ANSWER_KEY file.")


if __name__ == "__main__":
    main()
