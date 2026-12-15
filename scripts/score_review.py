"""
Score the second reviewer's sheets against the author's data: how much do they agree?

Inputs: the filled step 1 file (blind list of streets), the filled step 2 file (verification), and the answer key.
Reports, with 95% Wilson intervals:
  * street recall of the blind list: of the author's streets, how many the reviewer also found
  * street precision of the blind list: of the reviewer's streets, how many the author also has
  * step 2: share of the author's hazards the reviewer marked "right", and pins marked "yes"
Matching ignores case, accents and a leading "đường". Percent agreement on a small sample is descriptive only.

Usage:
  .venv/bin/python scripts/score_review.py --prefix docs/review/review_20261214
"""
import argparse
import csv
import os
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(__file__))

import rq2_stats  # noqa: E402


_PREFIXES = ("tuyến đường ", "đường ", "phố ", "tuyến ")


def fold(name):
    """Lower-case, drop one leading 'đường'-type word, then drop accents. The prefix is cut BEFORE accents are
    removed, otherwise a surname such as 'Dương' would be mistaken for 'đường'."""
    t = " ".join(unicodedata.normalize("NFC", name.lower()).split())      # a sheet typed on macOS may be NFD
    for p in _PREFIXES:
        if t.startswith(p):
            t = t[len(p):]
            break
    t = unicodedata.normalize("NFD", t.replace("đ", "d"))
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))[1:]


def pct(x, n):
    p, lo, hi = rq2_stats.wilson(x, n)
    return f"{x}/{n} = {p:.0%} (95% CI {lo:.0%} to {hi:.0%})" if n else "no data"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prefix", required=True)
    args = ap.parse_args()
    key = {r[0]: {fold(s) for s in r[2].split("|") if s} for r in rows(f"{args.prefix}_ANSWER_KEY_author_only.csv")}
    both = rev_total = auth_total = 0
    with open(f"{args.prefix}_step1_blind.csv", encoding="utf-8-sig", newline="") as f:
        step1 = list(csv.reader(f))
    col = next(i for i, h in enumerate(step1[0]) if h.startswith("STEP 1"))      # by header, not by position
    for r in step1[1:]:
        sid = r[0]
        reviewer = {fold(s) for s in r[col].replace(";", ",").replace("\n", ",").split(",") if s.strip()}
        if not reviewer and not r[col].strip():
            print(f"scenario {sid}: step 1 left empty, skipped")
            continue
        both += len(reviewer & key[sid])
        rev_total += len(reviewer)
        auth_total += len(key[sid])
    print("Step 1 (blind list of streets)")
    print("  recall of the author's streets:", pct(both, auth_total))
    print("  precision of the reviewer's streets:", pct(both, rev_total))
    right = pins = n = npins = 0
    for r in rows(f"{args.prefix}_step2_verify.csv"):
        verdict, pin = r[6].strip().lower(), r[7].strip().lower()
        if verdict:
            n += 1
            right += verdict == "right"
        if pin:
            npins += 1
            pins += pin == "yes"
    print("Step 2 (verification of the author's hazards)")
    print("  marked right:", pct(right, n))
    print("  pin on the street:", pct(pins, npins))


if __name__ == "__main__":
    main()
