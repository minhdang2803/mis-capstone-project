import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import other_hazards_routing as oh  # noqa: E402


def test_point_at_fraction_midpoint_of_straight_line():
    line = [[10.0, 106.0], [10.0, 106.02]]
    lat, lon = oh.point_at_fraction(line, 0.5)
    assert abs(lat - 10.0) < 1e-9 and abs(lon - 106.01) < 1e-6


def test_point_at_fraction_follows_the_bend_and_clamps():
    line = [[10.0, 106.0], [10.0, 106.01], [10.01, 106.01]]  # two legs of similar length
    lat, lon = oh.point_at_fraction(line, 0.5)
    assert abs(lat - 10.0) < 1e-3 and abs(lon - 106.01) < 1e-3  # near the corner
    assert oh.point_at_fraction(line, 2.0) == [10.01, 106.01]
    assert oh.point_at_fraction(line, -1.0) == [10.0, 106.0]


def test_incident_scenario_places_zone_on_route():
    sc = {"id": 7, "origin": {"lat": 10.0, "lon": 106.0}, "destination": {"lat": 10.0, "lon": 106.02}}
    route = {"coordinates": [[10.0, 106.0], [10.0, 106.02]]}
    inc = oh.incident_scenario(sc, route, "closure", 250.0)
    h = inc["ground_truth_hazards"][0]
    assert inc["id"] == "inc7" and h["radius_m"] == 250.0 and abs(h["lon"] - 106.01) < 1e-5


def test_summarise_incidents():
    rows = [{"source_id": 1, "feasible": True, "shortest_route_hits_zone": True, "avoided": True},
            {"source_id": 2, "feasible": False, "shortest_route_hits_zone": True, "avoided": False}]
    s = oh.summarise_incidents(rows)
    assert (s["n"], s["feasible"], s["avoided"], s["avoided_feasible"]) == (2, 1, 1, 1)
    assert s["unsolved_source_ids"] == [2]
