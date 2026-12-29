"""Offline tests for scripts/rq2_stats.py."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import rq2_stats as rs  # noqa: E402


def test_holm_known_values_and_order():
    assert rs.holm([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]
    assert rs.holm([0.5]) == [0.5]
    assert all(0 <= p <= 1 for p in rs.holm([0.4, 0.9, 0.7]))


def test_cochran_q_with_two_conditions_equals_mcnemar_chi2():
    higher = [1] * 8 + [0] * 2 + [1] * 5 + [0] * 5
    lower = [0] * 8 + [1] * 2 + [1] * 5 + [0] * 5
    b, c = 8, 2
    q, df, p = rs.cochran_q([higher, lower])
    assert df == 1 and abs(q - (b - c) ** 2 / (b + c)) < 1e-9 and 0 < p < 0.2


def test_cochran_q_no_information_is_not_significant():
    q, df, p = rs.cochran_q([[1, 1, 0], [1, 1, 0], [1, 1, 0]])
    assert (q, df, p) == (0.0, 2, 1.0)


def test_newcombe_interval_properties():
    diff, low, high = rs.newcombe_paired_diff_ci(30, 6, 1, 3)
    assert low < diff < high and abs(diff - 5 / 40) < 1e-12
    # swapping the two systems mirrors the interval
    d2, l2, h2 = rs.newcombe_paired_diff_ci(30, 1, 6, 3)
    assert abs(d2 + diff) < 1e-12 and abs(l2 + high) < 1e-9 and abs(h2 + low) < 1e-9
    # no discordance: centred on zero, and narrower with more scenarios
    _, l_a, h_a = rs.newcombe_paired_diff_ci(30, 0, 0, 10)
    _, l_b, h_b = rs.newcombe_paired_diff_ci(60, 0, 0, 20)
    assert abs(l_a + h_a) < 1e-9 and (h_b - l_b) < (h_a - l_a)


def test_newcombe_phi_is_corrected_when_there_are_no_discordant_pairs():
    """Without Newcombe's -n/2 correction the interval of a table with b = c = 0 and a = d collapsed to [0, 0]."""
    diff, low, high = rs.newcombe_paired_diff_ci(15, 0, 0, 15)
    assert diff == 0 and low < -0.05 and high > 0.05
    # pilot-like table: 35 both avoid, 5 neither, no discordant pair; 90% interval is NOT inside +-5 points
    r = rs.equivalence_test(35, 0, 0, 5, 0.05)
    assert r["ci90_high"] > 0.05 and r["equivalent"] is False


def test_newcombe_coverage_is_near_nominal():
    rng = random.Random(7)
    n, hits, reps = 60, 0, 600
    cells = (0.62, 0.08, 0.05, 0.25)  # a, b, c, d
    true = cells[1] - cells[2]
    for _ in range(reps):
        a = b = c = d = 0
        for _ in range(n):
            u = rng.random()
            if u < cells[0]:
                a += 1
            elif u < cells[0] + cells[1]:
                b += 1
            elif u < cells[0] + cells[1] + cells[2]:
                c += 1
            else:
                d += 1
        _, lo, hi = rs.newcombe_paired_diff_ci(a, b, c, d, rs.Z95)
        hits += lo <= true <= hi
    assert 0.92 <= hits / reps <= 0.99


def test_equivalence_needs_enough_scenarios():
    assert not rs.equivalence_test(25, 0, 0, 5, 0.05)["equivalent"]  # n = 30 is too small for +-5 points
    assert rs.equivalence_test(120, 0, 0, 40, 0.05)["equivalent"]
    assert not rs.equivalence_test(40, 12, 1, 7, 0.05)["equivalent"]  # a real gain is not equivalence
    out = rs.equivalence_test(120, 0, 0, 40, 0.05)
    assert out["ci90_low"] < 0 < out["ci90_high"]


def test_min_discordant_matches_the_plan():
    # the phase-2 RQ2 plan (git tag luanvan-2026-12-14): 5/0 gives p = 0.0625, so at alpha 0.0167 seven one-sided pairs are needed
    assert rs.mcnemar_min_discordant(0.05 / 3) == 7
    assert rs.mcnemar_min_discordant(0.05) == 6


def test_mcnemar_power_behaves():
    assert rs.mcnemar_power(40, 0.0, 0.0, 0.05) == 0.0
    low = rs.mcnemar_power(40, 0.05, 0.02, 0.05)
    high = rs.mcnemar_power(40, 0.40, 0.0, 0.05)
    assert low < 0.5 and high > 0.99
    assert rs.mcnemar_power(80, 0.05, 0.02, 0.05) > low


def test_equivalence_power_is_reproducible_and_grows_with_n():
    a = rs.equivalence_power(60, 0.80, 0.0, 0.0, 0.10, reps=400, seed=1)
    b = rs.equivalence_power(60, 0.80, 0.0, 0.0, 0.10, reps=400, seed=1)
    assert a == b
    assert rs.equivalence_power(120, 0.80, 0.0, 0.0, 0.10, reps=400, seed=1) >= a


def test_min_n_for_equivalence_is_monotone_in_delta():
    n5 = rs.min_n_for_equivalence(0.05)
    n10 = rs.min_n_for_equivalence(0.10)
    assert n10 is not None and n5 is not None and n10 < n5


def test_mcnemar_power_refuses_a_negative_cell():
    import pytest
    with pytest.raises(ValueError):
        rs.mcnemar_power(40, -0.1, 0.3, 0.05)
