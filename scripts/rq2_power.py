"""
Sample-size and power planning for the RQ2 phase-2 study (the phase-2 RQ2 plan (git tag luanvan-2026-12-14), sections 3 and 5).
Prints tables only; writes nothing, calls no API.

Usage:
  .venv/bin/python scripts/rq2_power.py
  .venv/bin/python scripts/rq2_power.py --n 40,60,80,100 --delta 0.05,0.10 --avoid 0.8 --reps 4000

Assumptions are inputs, not findings: --avoid is the share of scenarios both rounds avoid, --disc the
share where the two budgets disagree (split evenly under true equivalence).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import rq2_stats as rs  # noqa: E402


def floats(text):
    return [float(x) for x in text.split(",") if x.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", default="40,60,80,100")
    ap.add_argument("--delta", default="0.05,0.10")
    ap.add_argument("--avoid", type=float, default=0.80, help="share of scenarios both budgets avoid")
    ap.add_argument("--disc", default="0.0,0.05,0.10", help="shares of scenarios where the budgets disagree")
    ap.add_argument("--gain", default="0.15,0.30", help="0->1 gain (only-higher share) to detect")
    ap.add_argument("--alpha", type=float, default=0.05 / 3)
    ap.add_argument("--reps", type=int, default=4000)
    args = ap.parse_args()
    ns = [int(x) for x in args.n.split(",")]
    deltas, discs, gains = floats(args.delta), floats(args.disc), floats(args.gain)

    print(f"McNemar exact, alpha = {args.alpha:.4f}: at least {rs.mcnemar_min_discordant(args.alpha)} discordant "
          f"pairs, all in one direction, are needed to reach significance.")
    print(f"At alpha = 0.05 the figure is {rs.mcnemar_min_discordant(0.05)}.\n")

    print(f"Smallest n whose 90% Newcombe CI fits inside +-delta (concordant scenarios: {args.avoid:.0%} both avoid)")
    print(f"{'delta':>7}" + "".join(f"{d:>14}" for d in ("0 disagree", "2 disagree", "4 disagree", "6 disagree")))
    for delta in deltas:
        print(f"{delta:>7.2f}" + "".join(f"{str(rs.min_n_for_equivalence(delta, m, args.avoid)):>14}" for m in (0, 2, 4, 6)))

    print(f"\nPower to declare equivalence (simulated, {args.reps} reps, both-avoid share {args.avoid:.2f})")
    print(f"{'n':>5}{'delta':>7}" + "".join(f"{'disc ' + format(x, '.2f'):>12}" for x in discs))
    for n in ns:
        for delta in deltas:
            cells = []
            for disc in discs:
                both = max(0.0, args.avoid - disc / 2)
                cells.append(rs.equivalence_power(n, both, disc / 2, disc / 2, delta, reps=args.reps))
            print(f"{n:>5}{delta:>7.2f}" + "".join(f"{c:>12.3f}" for c in cells))

    print(f"\nPower of the 0->1 McNemar test (alpha {args.alpha:.4f}) when 'only higher' = gain, 'only lower' = 0.02")
    print(f"{'n':>5}" + "".join(f"{'gain ' + format(g, '.2f'):>12}" for g in gains))
    for n in ns:
        print(f"{n:>5}" + "".join(f"{rs.mcnemar_power(n, g, 0.02, args.alpha):>12.3f}" for g in gains))


if __name__ == "__main__":
    main()
