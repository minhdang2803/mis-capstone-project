"""
RQ2 analysis: effect of the Reflector's reflection budget (0-3 rounds) on avoidance and latency.

Decision rule fixed before any RQ2 result exists (docs/thi_nghiem/RQ2_PROTOCOL.md, thesis Section 7.2):
  * three adjacent comparisons 0-1, 1-2, 2-3 with exact two-sided McNemar, Bonferroni alpha = 0.05/3
  * H2 holds when 0 -> 1 is significant AND neither 1 -> 2 nor 2 -> 3 is.

Usage:
  .venv/bin/python scripts/analyze_rq2.py --prefix data/results_rq2 [--json data/rq2_summary.json]
  .venv/bin/python scripts/analyze_rq2.py --prefix data/results_rq2 --exclude 7,39   # the 40-scenario view
Reads {prefix}_k0.csv ... {prefix}_k3.csv (PROPOSED rows) and, if present, {prefix}_cold_k2.csv
(the same budget with an empty Perception cache). Writes only --json, and never overwrites it.
"""
import argparse
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(__file__))

from compare_b2plus import load, mcnemar_exact, safe  # noqa: E402
import rq2_stats  # noqa: E402

LEVELS = (0, 1, 2, 3)
ALPHA = 0.05 / 3
REPORTED_RQ1_K2 = 35  # 35/42 in the frozen RQ1 run; the cached run must reproduce it


def p95(values):
    values = sorted(values)
    return values[min(len(values) - 1, int(0.95 * (len(values) - 1)))] if values else None


def level_summary(rows, ids):
    ok = [rows[i] for i in ids if not rows[i]["error"]]
    lat = [float(r["latency_ms"]) for r in ok if r["latency_ms"] not in ("", None)]
    over = [float(r["overhead_km"]) for r in ok if r["overhead_km"] not in ("", None)]
    refl = [int(float(r["reflections"])) for r in ok if r["reflections"] not in ("", None)]
    return {
        "n": len(ids),
        "avoided": sum(1 for i in ids if safe(rows[i])),
        "errors": len(ids) - len(ok),
        "mean_overhead_km": round(statistics.mean(over), 3) if over else None,
        "median_latency_ms": round(statistics.median(lat), 1) if lat else None,
        "p95_latency_ms": round(p95(lat), 1) if lat else None,
        "mean_reflections_used": round(statistics.mean(refl), 2) if refl else None,
        "scenarios_that_used_a_reflection": sum(1 for r in refl if r > 0),
    }


def analyze(runs, cold=None, out=print, exclude=()):
    """runs: {level: {scenario_id: row}} for PROPOSED. Returns the structured result.
    exclude: scenario ids left out, e.g. (7, 39), where Perception finds nothing so no budget can matter."""
    sets = {k: set(runs[k]) for k in LEVELS}
    full = sorted(set.intersection(*sets.values()))
    ids = sorted(set(full) - set(exclude))
    result = {"n_scenarios": len(ids), "excluded": sorted(exclude), "levels": {}, "pairs": {}}
    missing = {k: sorted(set.union(*sets.values()) - s) for k, s in sets.items()}
    missing = {k: v for k, v in missing.items() if v}
    if missing:
        out(f"!! budgets do not cover the same scenarios (missing {missing}); a pass ended early, rerun it.")
    if not ids:
        out("!! no scenario left to compare")
        result.update(clean=False, h2_supported=False, k2_matches_rq1=None)
        return result
    out(f"RQ2: {len(ids)} scenarios, PROPOSED with a reflection budget of 0, 1, 2, 3")
    out(f"\n{'budget':>6}{'avoided':>10}{'rate':>8}{'overhead km':>13}{'median ms':>11}{'p95 ms':>9}"
        f"{'refl used':>11}{'errors':>8}")
    for k in LEVELS:
        s = level_summary(runs[k], ids)
        result["levels"][k] = s
        out(f"{k:>6}{s['avoided']:>6}/{s['n']:<3}{s['avoided'] / s['n'] * 100:7.1f}%"
            f"{s['mean_overhead_km'] if s['mean_overhead_km'] is not None else '-':>13}"
            f"{s['median_latency_ms'] if s['median_latency_ms'] is not None else '-':>11}"
            f"{s['p95_latency_ms'] if s['p95_latency_ms'] is not None else '-':>9}"
            f"{s['mean_reflections_used'] if s['mean_reflections_used'] is not None else '-':>11}{s['errors']:>8}")
    bad = {k: v["errors"] for k, v in result["levels"].items() if v["errors"]}
    if bad:
        out(f"\n!! rows with errors {bad}: errored scenarios count as not avoided, so the comparison is not clean; "
            "rerun before reporting.")
    result["clean"] = not bad and not missing

    out(f"\nAdjacent comparisons, exact McNemar, Bonferroni alpha = {ALPHA:.4f}")
    out(f"{'pair':>6}{'only higher':>13}{'only lower':>12}{'p':>10}  verdict")
    for lo, hi in ((0, 1), (1, 2), (2, 3)):
        gain, loss, p = mcnemar_exact(runs[hi], runs[lo], ids)
        sig = p < ALPHA
        result["pairs"][f"{lo}-{hi}"] = {"only_higher": gain, "only_lower": loss, "p": p, "significant": sig}
        out(f"{lo}-{hi:>4}{gain:>13}{loss:>12}{p:>10.3g}  {'significant' if sig else 'not significant'}")
    pr = result["pairs"]
    gain01 = pr["0-1"]["only_higher"] > pr["0-1"]["only_lower"]  # significant AND in the right direction
    h2 = pr["0-1"]["significant"] and gain01 and not pr["1-2"]["significant"] and not pr["2-3"]["significant"]
    result["h2_supported"] = bool(h2 and result["clean"])
    out(f"\nH2 (0->1 significant, 1->2 and 2->3 not): {'SUPPORTED' if result['h2_supported'] else 'NOT supported'}")

    # the RQ1 consistency check is on the full 42-scenario set, whatever was excluded above
    k2 = level_summary(runs[2], full)["avoided"]
    result["k2_matches_rq1"] = (k2 == REPORTED_RQ1_K2) if len(full) == 42 else None
    if len(full) == 42:
        out(f"Sanity: budget 2 avoids {k2}/42; the frozen RQ1 run reported {REPORTED_RQ1_K2}/42 "
            f"-> {'consistent' if k2 == REPORTED_RQ1_K2 else 'DIFFERENT, find out why before using these numbers'}")

    if cold:
        cids = sorted(set(cold) & set(ids))
        c, w = level_summary(cold, cids), level_summary(runs[2], cids)
        same = sum(1 for i in cids if safe(cold[i]) == safe(runs[2][i]))
        result["cache_effect_k2"] = {"cold": c, "warm": w, "same_verdict": same, "n": len(cids)}
        out("\nCache effect at budget 2 (cold = empty cache, every scenario calls Gemini; warm = all hits)")
        out(f"  median latency {c['median_latency_ms']} -> {w['median_latency_ms']} ms, "
            f"p95 {c['p95_latency_ms']} -> {w['p95_latency_ms']} ms; same verdict in {same}/{len(cids)} scenarios")
    return result


def paired_table(higher, lower, ids):
    """(a, b, c, d) for the paired 2x2: both avoid, only higher, only lower, neither."""
    a = sum(1 for i in ids if safe(higher[i]) and safe(lower[i]))
    b = sum(1 for i in ids if safe(higher[i]) and not safe(lower[i]))
    c = sum(1 for i in ids if safe(lower[i]) and not safe(higher[i]))
    return a, b, c, len(ids) - a - b - c


def extended(runs, ids, delta, out=print):
    """Phase-2 additions (the phase-2 RQ2 plan (git tag luanvan-2026-12-14) section 5). Not part of the pilot's pre-registered rule.
    Every budget below the top one (k = 0 included) is compared with the top budget by a 90% Newcombe CI (equivalence within +-delta); adjacent
    McNemar p-values get Holm adjustment; Cochran's Q tests all budgets together."""
    top = max(LEVELS)
    res = {"delta": delta, "vs_top": {}, "holm_adjacent": {}}
    out(f"\nExtended: equivalence to budget {top} within +-{delta:.2f} (90% Newcombe CI of the paired difference)")
    out(f"{'k':>3}{'only k':>8}{'only top':>10}{'diff':>8}{'CI90 low':>10}{'CI90 high':>11}  verdict")
    for k in LEVELS:
        if k == top:
            continue
        a, b, c, d = paired_table(runs[k], runs[top], ids)
        eq = rq2_stats.equivalence_test(a, b, c, d, delta)
        res["vs_top"][k] = {"only_k": b, "only_top": c, **eq}
        out(f"{k:>3}{b:>8}{c:>10}{eq['diff']:>8.3f}{eq['ci90_low']:>10.3f}{eq['ci90_high']:>11.3f}  "
            f"{'equivalent' if eq['equivalent'] else 'not shown equivalent'}")
    keys = ("0-1", "1-2", "2-3")
    raw = []
    for lo, hi in ((0, 1), (1, 2), (2, 3)):
        raw.append(mcnemar_exact(runs[hi], runs[lo], ids)[2])
    adj = rq2_stats.holm(raw)
    out("Holm-adjusted adjacent McNemar p: " + ", ".join(f"{k} {a:.3g}" for k, a in zip(keys, adj)))
    res["holm_adjacent"] = dict(zip(keys, adj))
    cols = [[1 if safe(runs[k][i]) else 0 for i in ids] for k in LEVELS]
    q, df, p = rq2_stats.cochran_q(cols)
    res["cochran_q"] = {"Q": q, "df": df, "p": p}
    out(f"Cochran's Q over budgets 0-3: Q = {q:.2f}, df = {df}, p = {p:.3g}")
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--json", default="")
    ap.add_argument("--exclude", default="", help="comma-separated scenario ids to leave out, e.g. 7,39")
    ap.add_argument("--extended", action="store_true",
                    help="also print the phase-2 analyses (equivalence, Holm, Cochran's Q); needs --delta")
    ap.add_argument("--delta", type=float, default=None, help="equivalence margin as a proportion, e.g. 0.10")
    args = ap.parse_args()
    exclude = tuple(int(x) for x in args.exclude.split(",") if x.strip())
    if args.json and os.path.exists(args.json):
        sys.exit(f"{args.json} already exists; choose a new --json")
    runs = {k: load(f"{args.prefix}_k{k}.csv")["PROPOSED"] for k in LEVELS}
    cold_path = f"{args.prefix}_cold_k2.csv"
    cold = load(cold_path)["PROPOSED"] if os.path.exists(cold_path) else None
    result = analyze(runs, cold, exclude=exclude)
    if args.extended:
        if args.delta is None:
            sys.exit("--extended needs --delta (the equivalence margin is fixed in the protocol, not chosen here)")
        ids = sorted(set.intersection(*(set(runs[k]) for k in LEVELS)) - set(exclude))
        result["extended"] = extended(runs, ids, args.delta)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\nWrote {args.json}")


if __name__ == "__main__":
    main()
