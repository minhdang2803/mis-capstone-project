"""Offline tests for scripts/detour_search_4cases.py (no OSRM)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import detour_search_4cases as d  # noqa: E402


def test_margin_is_negative_inside_and_positive_outside():
    hz = [{"lat": 10.80, "lon": 106.70, "radius_m": 300}]
    through = [(10.79, 106.70), (10.81, 106.70)]                 # passes the centre
    beside = [(10.79, 106.71), (10.81, 106.71)]                  # about 1.09 km east
    assert d.margin(through, hz) < -290
    assert 750 < d.margin(beside, hz) < 800


def test_margin_sees_a_crossing_between_far_apart_vertices():
    """A long straight segment with both ends outside must still count the part inside the circle."""
    hz = [{"lat": 10.80, "lon": 106.70, "radius_m": 200}]
    assert d.margin([(10.80, 106.68), (10.80, 106.72)], hz) < -190


def test_offset_moves_the_requested_distance():
    p = d.offset(10.8, 106.7, 1000, 90)
    assert abs(d.hav_m((10.8, 106.7), p) - 1000) < 5
