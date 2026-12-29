"""
Statistics for the RQ2 phase-2 analysis (the phase-2 RQ2 plan (git tag luanvan-2026-12-14), section 5). Pure functions, no I/O,
no Gemini. The pilot analysis (scripts/analyze_rq2.py) keeps its pre-registered rule; these are the
additions the powered study needs.

  * newcombe_paired_diff_ci   CI for a paired difference of two proportions (Newcombe 1998, method 10)
  * equivalence_test          TOST by CI inclusion: the 90% CI of the paired difference lies inside (-delta, +delta)
  * cochran_q                 omnibus test over k >= 2 paired binary outcomes
  * holm                      Holm step-down adjusted p-values
  * mcnemar_min_discordant    fewest one-sided discordant pairs that reach significance
  * mcnemar_power             exact power of the two-sided McNemar test
  * equivalence_power         simulated probability that the equivalence test succeeds

Paired 2x2 table, "higher" = the system with more rounds, "lower" = the system with fewer:
  a = both avoid, b = only higher avoids, c = only lower avoids, d = neither avoids; n = a + b + c + d.
"""
import math
import random

from scipy import stats

Z90 = 1.6448536269514722  # 90% two-sided = two one-sided tests at 5%
Z95 = 1.959963984540054


def wilson(x, n, z=Z95):
    """Wilson score interval for x successes out of n. Returns (point, low, high)."""
    if n <= 0:
        return (float("nan"), 0.0, 1.0)
    p = x / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (p, max(0.0, centre - half), min(1.0, centre + half))


def newcombe_paired_diff_ci(a, b, c, d, z=Z95):
    """Newcombe (1998) method 10 for p_higher - p_lower on a paired 2x2 table. Returns (D, low, high)."""
    n = a + b + c + d
    if n <= 0:
        raise ValueError("empty table")
    p1, l1, u1 = wilson(a + b, n, z)  # higher
    p2, l2, u2 = wilson(a + c, n, z)  # lower
    denom = (a + b) * (c + d) * (a + c) * (b + d)
    # Newcombe's corrected phi: A = ad - bc, C = A - n/2 if A > n/2, 0 if 0 <= A <= n/2, A if A < 0. Without the
    # -n/2 term, phi reaches 1 when b = c = 0 and the interval collapses (e.g. 15/0/0/15 gave [0, 0]).
    A = a * d - b * c
    C = A - n / 2 if A > n / 2 else (0.0 if A >= 0 else float(A))
    phi = C / math.sqrt(denom) if denom > 0 else 0.0
    diff = p1 - p2
    low = diff - math.sqrt(max(0.0, (p1 - l1) ** 2 + (u2 - p2) ** 2 - 2 * phi * (p1 - l1) * (u2 - p2)))
    high = diff + math.sqrt(max(0.0, (u1 - p1) ** 2 + (p2 - l2) ** 2 - 2 * phi * (u1 - p1) * (p2 - l2)))
    return diff, max(-1.0, low), min(1.0, high)


def equivalence_test(a, b, c, d, delta):
    """Equivalent (higher ~ lower within +-delta) when the 90% CI of the paired difference lies inside (-delta, delta)."""
    diff, low, high = newcombe_paired_diff_ci(a, b, c, d, Z90)
    return {"diff": diff, "ci90_low": low, "ci90_high": high, "delta": delta,
            "equivalent": bool(low > -delta and high < delta)}


def cochran_q(columns):
    """columns: list of k equal-length 0/1 lists (one per condition, same scenarios in the same order).
    Returns (Q, df, p). Rows that are all 0 or all 1 carry no information and drop out of Q by construction."""
    k = len(columns)
    if k < 2:
        raise ValueError("need at least two conditions")
    n = len(columns[0])
    if any(len(col) != n for col in columns):
        raise ValueError("conditions must cover the same scenarios")
    col_tot = [sum(col) for col in columns]
    row_tot = [sum(columns[j][i] for j in range(k)) for i in range(n)]
    total = sum(col_tot)
    denom = k * total - sum(r * r for r in row_tot)
    if denom == 0:
        return 0.0, k - 1, 1.0
    q = (k - 1) * (k * sum(t * t for t in col_tot) - total * total) / denom
    return q, k - 1, float(stats.chi2.sf(q, k - 1))


def holm(pvalues):
    """Holm step-down adjusted p-values, returned in the input order."""
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    adjusted = [0.0] * m
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def _mcnemar_p(b, c):
    m = b + c
    if m == 0:
        return 1.0
    return min(1.0, 2 * float(stats.binom.cdf(min(b, c), m, 0.5)))


def mcnemar_min_discordant(alpha):
    """Fewest discordant pairs, all in one direction, for which the exact two-sided McNemar test gives p < alpha."""
    m = 1
    while _mcnemar_p(m, 0) >= alpha:
        m += 1
    return m


_REJECT_CACHE = {}


def _reject_set(m, alpha):
    """b values (0..m) for which the exact two-sided McNemar test rejects, given m discordant pairs."""
    key = (m, alpha)
    if key not in _REJECT_CACHE:
        _REJECT_CACHE[key] = [b for b in range(m + 1) if _mcnemar_p(b, m - b) < alpha]
    return _REJECT_CACHE[key]


def mcnemar_power(n, p_only_higher, p_only_lower, alpha):
    """Exact power of the two-sided McNemar test for n pairs (cell probabilities of the two discordant cells).
    Only discordant counts within 8 standard deviations of the mean carry probability mass worth summing."""
    if p_only_higher < 0 or p_only_lower < 0:
        raise ValueError("discordant probabilities must not be negative")
    pd = p_only_higher + p_only_lower
    if not 0 <= pd <= 1:
        raise ValueError("discordant probabilities must sum to at most 1")
    if pd == 0:
        return 0.0
    share = p_only_higher / pd
    sd = math.sqrt(n * pd * (1 - pd))
    lo = max(1, int(n * pd - 8 * sd))
    hi = min(n, int(n * pd + 8 * sd) + 1)
    power = 0.0
    for m in range(lo, hi + 1):
        pm = float(stats.binom.pmf(m, n, pd))
        rej = _reject_set(m, alpha)
        if rej:
            power += pm * float(stats.binom.pmf(rej, m, share).sum())
    return power


def equivalence_power(n, p_both, p_only_higher, p_only_lower, delta, reps=20000, seed=20261214):
    """Probability that the 90% Newcombe CI falls inside (-delta, delta), by simulating n paired scenarios.
    p_both = both avoid; the fourth cell is the remainder. Fixed seed, so the result is reproducible."""
    p_neither = 1 - p_both - p_only_higher - p_only_lower
    if p_neither < -1e-12:
        raise ValueError("cell probabilities exceed 1")
    cuts = (p_both, p_both + p_only_higher, p_both + p_only_higher + p_only_lower)
    rng = random.Random(seed)
    hits = 0
    for _ in range(reps):
        a = b = c = d = 0
        for _ in range(n):
            u = rng.random()
            if u < cuts[0]:
                a += 1
            elif u < cuts[1]:
                b += 1
            elif u < cuts[2]:
                c += 1
            else:
                d += 1
        if equivalence_test(a, b, c, d, delta)["equivalent"]:
            hits += 1
    return hits / reps


def min_n_for_equivalence(delta, discordant_pairs=0, avoid_share=0.8, n_max=500):
    """Smallest n for which a table with `discordant_pairs` split evenly gives a 90% CI inside (-delta, delta).
    The concordant remainder is split by `avoid_share` into 'both avoid' and 'neither avoids' (the split matters
    because it sets the correlation of the pair). A planning bound, not a power calculation."""
    for n in range(max(4, discordant_pairs + 1), n_max + 1):
        b = discordant_pairs // 2
        c = discordant_pairs - b
        rest = n - b - c
        a = round(avoid_share * rest)
        if equivalence_test(a, b, c, rest - a, delta)["equivalent"]:
            return n
    return None
