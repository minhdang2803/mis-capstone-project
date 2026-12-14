import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import radius_sensitivity as rs  # noqa: E402


def _scenario():
    return {"id": 1, "ground_truth_hazards": [
        {"street": "A", "lat": 10.8, "lon": 106.7, "radius_m": 350.0},
        {"street": "B", "lat": 10.81, "lon": 106.71, "radius_m": 200.0}]}


def test_with_radius_sets_all_and_keeps_input():
    sc = _scenario()
    out = rs.with_radius(sc, 500)
    assert [h["radius_m"] for h in out["ground_truth_hazards"]] == [500.0, 500.0]
    assert [h["radius_m"] for h in sc["ground_truth_hazards"]] == [350.0, 200.0]


def test_summarise_counts_feasible_subset():
    rows = [
        {"id": 1, "feasible": True, "avoided_matched": True, "avoided_vs_std": True},
        {"id": 2, "feasible": True, "avoided_matched": False, "avoided_vs_std": True},
        {"id": 3, "feasible": False, "avoided_matched": False, "avoided_vs_std": False},
    ]
    s = rs.summarise(rows)
    assert (s["n"], s["feasible"]) == (3, 2)
    assert (s["matched_all"], s["matched_feasible"]) == (1, 1)
    assert (s["vs_std_all"], s["vs_std_feasible"]) == (2, 2)
    assert s["unsolved_matched_ids"] == [2, 3]
