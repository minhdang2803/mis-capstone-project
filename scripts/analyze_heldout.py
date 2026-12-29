"""
Pre-registered analysis of the held-out run (written 2026-12-01, BEFORE the held-out set was run).

Reports exactly what docs/thi_nghiem/HELDOUT_PROTOCOL.md commits to, so the numbers cannot be chosen after
seeing them:
  1. avoidance rate per system: all scenarios, news-only, synthetic-only
  2. PRIMARY test: PROPOSED vs B2+ on held-out, exact two-sided McNemar, alpha = 0.05
  3. secondary: PROPOSED vs B2, PROPOSED vs B1+, B2+ vs B2 (Bonferroni over these three)
  4. secondary: PROPOSED vs B2+ pooled with the 42 v2 scenarios (62 in all)
  5. detour on scenarios both PROPOSED and B2+ solved: medians and sign test
  6. PROPOSED failures split into "perception missed a hazard" and "saw every hazard, not repaired"

Usage:
  .venv/bin/python scripts/analyze_heldout.py --results data/results_rq1_heldout.csv \
      [--scenarios data/scenarios_heldout.json] [--v2 data/results_rq1_v2_reflector2.csv] \
      [--v2-b2plus data/results_rq1_v2_b2plus.csv]
Reads only; writes nothing.
"""
import argparse
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(__file__))

from math import comb  # noqa: E402

from compare_b2plus import load, mcnemar_exact, safe, sign_test  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NAMES = {"B1_OSRM": "B1", "B2_SINGLE_AGENT": "B2", "B2PLUS_VERIFIER": "B2+", "B1PLUS_ABLATION": "B1+", "PROPOSED": "PROPOSED"}
SECONDARY = (("PROPOSED", "B2_SINGLE_AGENT"), ("PROPOSED", "B1PLUS_ABLATION"), ("B2PLUS_VERIFIER", "B2_SINGLE_AGENT"))


def count(rows, ids):
    return sum(1 for i in ids if safe(rows[i]))


def _binom_cdf(k, n, p):
    return sum(comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k + 1))


def clopper_pearson(k, n, level=0.95):
    """Exact two-sided confidence interval for k successes out of n (bisection, no scipy)."""
    if n == 0:
        return float("nan"), float("nan")
    a = (1 - level) / 2

    def solve(f):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo + hi) / 2

    lower = 0.0 if k == 0 else solve(lambda p: 1 - _binom_cdf(k - 1, n, p) < a)
    upper = 1.0 if k == n else solve(lambda p: _binom_cdf(k, n, p) > a)
    return lower, upper


def avoidance_table(runs, groups):
    lines = [f"  {'system':<9}" + "".join(f"{g:>16}" for g in groups)]
    for sys_id, label in NAMES.items():
        if sys_id not in runs:
            continue
        cells = []
        for ids in groups.values():
            n = count(runs[sys_id], ids)
            cells.append(f"{n:>4}/{len(ids):<3}{(n / len(ids) * 100 if ids else float('nan')):5.1f}%")
        lines.append(f"  {label:<9}" + "".join(f"{c:>16}" for c in cells))
    return "\n".join(lines)


def analyze(runs, scenarios, v2=None, v2_b2plus=None, out=print):
    ids = sorted(runs["PROPOSED"])
    kind = {s["id"]: s.get("source_type", "news") for s in scenarios}
    groups = {
        "all": ids,
        "news": [i for i in ids if kind.get(i) == "news"],
        "synthetic": [i for i in ids if kind.get(i) == "synthetic"],
    }
    errors = {NAMES[s]: [i for i in ids if runs[s][i]["error"]] for s in runs if s in NAMES}
    out(f"Held-out: {len(ids)} scenarios ({len(groups['news'])} news, {len(groups['synthetic'])} synthetic)")
    out(f"Errors per system: {errors}")

    out("\n1. Avoidance rate")
    out(avoidance_table(runs, groups))
    k, n = count(runs["PROPOSED"], ids), len(ids)
    lo, hi = clopper_pearson(k, n)
    out(f"  PROPOSED {k}/{n}, exact 95% CI {lo * 100:.1f}-{hi * 100:.1f}% "
        f"(in-sample v2: 83.3%; {'inside' if lo <= 0.833 <= hi else 'OUTSIDE'} the interval)")

    result = {}
    if "B2PLUS_VERIFIER" in runs:
        x, y, p = mcnemar_exact(runs["PROPOSED"], runs["B2PLUS_VERIFIER"], ids)
        result["primary"] = (x, y, p)
        out("\n2. PRIMARY: PROPOSED vs B2+ (exact McNemar, alpha 0.05)")
        out(f"  only PROPOSED {x}, only B2+ {y}, p = {p:.3g} -> {'significant' if p < 0.05 else 'not significant'}")

    out("\n3. Secondary comparisons (Bonferroni alpha = 0.05/3 = 0.0167)")
    for a, b in SECONDARY:
        if a in runs and b in runs:
            x, y, p = mcnemar_exact(runs[a], runs[b], ids)
            out(f"  {NAMES[a]} vs {NAMES[b]}: {x}/{y}, p = {p:.3g}{'  *' if p < 0.05 / 3 else ''}")

    if v2 and v2_b2plus and "B2PLUS_VERIFIER" in runs:
        prop = {**{("v2", i): r for i, r in v2["PROPOSED"].items()}, **{("ho", i): r for i, r in runs["PROPOSED"].items()}}
        b2p = {**{("v2", i): r for i, r in v2_b2plus["B2PLUS_VERIFIER"].items()},
               **{("ho", i): r for i, r in runs["B2PLUS_VERIFIER"].items()}}
        pooled = sorted(set(prop) & set(b2p))
        x, y, p = mcnemar_exact(prop, b2p, pooled)
        out(f"\n4. Pooled v2 + held-out ({len(pooled)} scenarios): PROPOSED {count(prop, pooled)}, "
            f"B2+ {count(b2p, pooled)}; McNemar {x}/{y}, p = {p:.3g}")

    if "B2PLUS_VERIFIER" in runs:
        prop, b2p = runs["PROPOSED"], runs["B2PLUS_VERIFIER"]
        both = [i for i in ids if safe(prop[i]) and safe(b2p[i])]
        out(f"\n5. Detour where both PROPOSED and B2+ avoid the flood ({len(both)} scenarios)")
        if both:
            po = [float(prop[i]["overhead_km"]) for i in both]
            bo = [float(b2p[i]["overhead_km"]) for i in both]
            longer, shorter, p = sign_test([b - a for a, b in zip(po, bo)])
            out(f"  median PROPOSED {statistics.median(po):.2f} km, B2+ {statistics.median(bo):.2f} km; "
                f"B2+ longer in {longer}, shorter in {shorter}, sign test p = {p:.3g}")

    prop = runs["PROPOSED"]
    fails = [i for i in ids if not safe(prop[i])]
    missed = [i for i in fails if prop[i]["extraction_recall"] and float(prop[i]["extraction_recall"]) < 1.0]
    out("\n6. PROPOSED failures")
    out(f"  perception missed a hazard: {missed}")
    out(f"  saw every hazard, not repaired: {[i for i in fails if i not in missed and not prop[i]['error']]}")
    out(f"  errors: {[i for i in fails if prop[i]['error']]}")
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--scenarios", default=os.path.join(ROOT, "data", "scenarios_heldout.json"))
    ap.add_argument("--v2", default=os.path.join(ROOT, "data", "results_rq1_v2_reflector2.csv"))
    ap.add_argument("--v2-b2plus", default=os.path.join(ROOT, "data", "results_rq1_v2_b2plus.csv"))
    args = ap.parse_args()
    with open(args.scenarios, encoding="utf-8") as f:
        scenarios = json.load(f)
    analyze(load(args.results), scenarios, load(args.v2), load(args.v2_b2plus))


if __name__ == "__main__":
    main()
