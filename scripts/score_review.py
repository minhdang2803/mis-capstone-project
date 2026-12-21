"""
Score the second reviewer's sheets against the author's data: how much do they agree?

Inputs: the filled step 1 file (blind list of streets), the filled step 2 file (verification), and the answer key.
Reports, with 95% Wilson intervals:
  * street recall of the blind list: of the author's streets, how many the reviewer also found
  * street precision of the blind list: of the reviewer's streets, how many the author also has
  * step 2: share of the author's hazards the reviewer marked "right", and pins marked "yes"
Matching ignores case, accents and a leading "đường". Percent agreement on a small sample is descriptive only.

Usage:
  .venv/bin/python scripts/score_review.py --prefix docs/review/review_20261215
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


def read_sheet(path):
    """All rows of a sheet, header included. Accepts the comma CSV the scripts write and the semicolon CSV that Excel
    writes under a Vietnamese locale. A file that is not UTF-8 stops with a message instead of a wrong score."""
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            text = f.read()
    except UnicodeDecodeError:
        sys.exit(f"{path}: not UTF-8. Save it again as 'CSV UTF-8' and rerun.")
    head = text.split("\n", 1)[0]
    delim = ";" if head.count(";") > head.count(",") else ","
    return list(csv.reader(text.splitlines(), delimiter=delim))


def rows(path):
    return read_sheet(path)[1:]


def sid(cell):
    """'42', ' 42 ' and '42.0' (a number re-saved by a spreadsheet) are the same scenario."""
    cell = cell.strip()
    try:
        return str(int(float(cell)))
    except ValueError:
        return cell


# Step 2 answers. The sheet asks in English, the printed form in Vietnamese; accept both, with or without accents.
_VERDICT = {"right": "right", "dung": "right", "wrong": "wrong", "sai": "wrong",
            "unclear": "unclear", "chua ro": "unclear", "khong ro": "unclear", "?": "unclear"}
_PIN = {"yes": "yes", "co": "yes", "no": "no", "khong": "no",
        "unclear": "unclear", "chua ro": "unclear", "khong ro": "unclear", "?": "unclear"}


def answer(cell, table):
    """Normalised answer, '' for an empty cell, or None for a word the table does not know."""
    key = fold(cell).strip(" .!")
    if not key:
        return ""
    return table.get(key)


def split_streets(cell):
    """A reviewer may separate streets with commas, semicolons, new lines, '/' or the word 'và'."""
    for sep in (";", "\n", "/", " và ", " Và "):
        cell = cell.replace(sep, ",")
    return [s for s in cell.split(",") if s.strip()]


def pct(x, n):
    p, lo, hi = rq2_stats.wilson(x, n)
    return f"{x}/{n} = {p:.0%} (95% CI {lo:.0%} to {hi:.0%})" if n else "no data"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prefix", required=True)
    args = ap.parse_args()
    key = {sid(r[0]): {fold(s) for s in r[2].split("|") if s} for r in rows(f"{args.prefix}_ANSWER_KEY_author_only.csv")}
    both = rev_total = auth_total = 0
    step1 = read_sheet(f"{args.prefix}_step1_blind.csv")
    col = next(i for i, h in enumerate(step1[0]) if h.startswith("STEP 1"))      # by header, not by position
    for r in step1[1:]:
        s = sid(r[0])
        if s not in key:
            sys.exit(f"step 1: scenario {r[0]!r} is not in the answer key")
        reviewer = {fold(x) for x in split_streets(r[col])}
        if not reviewer:
            print(f"scenario {s}: step 1 left empty, skipped")
            continue
        found = reviewer & key[s]
        print(f"  scenario {s}: author {sorted(key[s])}, reviewer {sorted(reviewer)}, both {len(found)}")
        both += len(found)
        rev_total += len(reviewer)
        auth_total += len(key[s])
    print("Step 1 (blind list of streets); a name the author wrote differently counts as a miss: check the lines above")
    print("  recall of the author's streets:", pct(both, auth_total))
    print("  precision of the reviewer's streets:", pct(both, rev_total))
    right = pins = n = npins = 0
    unknown = []
    for r in rows(f"{args.prefix}_step2_verify.csv"):
        r = r + [""] * (8 - len(r))
        verdict, pin = answer(r[6], _VERDICT), answer(r[7], _PIN)
        if verdict is None or pin is None:
            unknown.append(f"scenario {r[0]} {r[1]}: {r[6]!r} / {r[7]!r}")
        if verdict:
            n += 1
            right += verdict == "right"
        if pin:
            npins += 1
            pins += pin == "yes"
    print("Step 2 (verification of the author's hazards)")
    print("  marked right:", pct(right, n))
    print("  pin on the street:", pct(pins, npins))
    if unknown:
        print("  NOT COUNTED, answer not recognised (fix the sheet or read by hand):")
        for u in unknown:
            print("   ", u)


if __name__ == "__main__":
    main()
