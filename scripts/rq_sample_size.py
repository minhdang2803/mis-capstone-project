"""
How many scenarios would the main RQ1 comparison (PROPOSED vs B2+) need? Prints tables only; no I/O, no API.

The test is the exact two-sided McNemar on discordant pairs. Inputs are the shares of scenarios where only
PROPOSED avoids (p10) and only B2+ avoids (p01). The observed pairs are reported by the thesis:
  42 scenarios: 12 / 3   held-out 20: 6 / 0   pooled 62: 18 / 3
Observed rates are noisy (few discordant pairs), so the table also shows more cautious rates. The planning
numbers are assumptions, not findings.

Usage:
  .venv/bin/python scripts/rq_sample_size.py
  .venv/bin/python scripts/rq_sample_size.py --target 0.8 --alphas 0.05,0.01
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import rq2_stats as rs  # noqa: E402

SCENARIOS = (
    ("observed, 42 scenarios", 12 / 42, 3 / 42),
    ("observed, pooled 62", 18 / 62, 3 / 62),
    ("cautious A (fewer discordant, 70% for PROPOSED)", 0.20, 0.086),
    ("cautious B (a quarter discordant, 70% for PROPOSED)", 0.175, 0.075),
    ("cautious C (a fifth discordant, 60% for PROPOSED)", 0.12, 0.08),
)


def needed(p10, p01, alpha, target, n_max=600):
    for n in range(10, n_max + 1):
        if rs.mcnemar_power(n, p10, p01, alpha) >= target:
            return n
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", type=float, default=0.80, help="wanted power")
    ap.add_argument("--alphas", default="0.05,0.01")
    args = ap.parse_args()
    alphas = [float(a) for a in args.alphas.split(",")]
    print(f"Scenarios needed for power {args.target:.0%}, exact two-sided McNemar\n")
    print(f"{'assumed rates':<54}{'p10':>7}{'p01':>7}" + "".join(f"{'alpha ' + format(a, 'g'):>12}" for a in alphas))
    for name, p10, p01 in SCENARIOS:
        cells = "".join(f"{needed(p10, p01, a, args.target) or '>600'!s:>12}" for a in alphas)
        print(f"{name:<54}{p10:>7.3f}{p01:>7.3f}{cells}")
    print("\nPower actually reached by the held-out size (20 scenarios) and the 42-scenario set, alpha 0.05")
    for name, p10, p01 in SCENARIOS:
        print(f"{name:<54}  n=20: {rs.mcnemar_power(20, p10, p01, 0.05):.2f}   n=42: {rs.mcnemar_power(42, p10, p01, 0.05):.2f}")


if __name__ == "__main__":
    main()
