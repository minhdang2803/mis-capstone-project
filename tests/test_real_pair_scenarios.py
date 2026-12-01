"""Offline tests for scripts/build_real_pair_scenarios.py (routing is faked; no OSRM, no LLM)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import build_real_pair_scenarios as brp  # noqa: E402

ZONE = {"street": "Kha Vạn Cân", "lat": 10.850, "lon": 106.750, "radius_m": 300}
EVENT_CROSSED = {"id": 7, "title": "Ngập Kha Vạn Cân", "news_context": "Kha Vạn Cân ngập sâu", "ground_truth_hazards": [ZONE]}
EVENT_ELSEWHERE = {"id": 9, "title": "Ngập nơi khác", "news_context": "Nơi khác ngập",
                   "ground_truth_hazards": [{"street": "X", "lat": 10.700, "lon": 106.600, "radius_m": 300}]}


def snap(p):
    return {"point": p, "snap_distance_m": 5.0}


def straight(o, d):
    # a straight two-point "route" is enough for the geometric judge
    return {"coordinates": [o, d], "distance_m": 3000.0}


def pair(pid, o, d):
    return {"id": pid, "origin": {"name": "A", "lat": o[0], "lon": o[1]}, "destination": {"name": "B", "lat": d[0], "lon": d[1]}}


def test_trip_through_a_zone_pairs_with_that_event_only():
    scenarios, report = brp.build([pair(1, (10.835, 106.750), (10.865, 106.750))],
                                  brp.events_from([EVENT_CROSSED, EVENT_ELSEWHERE]), straight, snap, 3)
    assert [s["event_from_v2_id"] for s in scenarios] == [7]
    assert scenarios[0]["ground_truth_hazards"] == [ZONE] and scenarios[0]["id"] == 1
    assert report[0]["status"] == "ok"


def test_trip_missing_every_zone_is_reported_not_built():
    scenarios, report = brp.build([pair(2, (10.835, 106.800), (10.865, 106.800))],
                                  [EVENT_CROSSED], straight, snap, 3)
    assert scenarios == [] and report[0]["status"] == "no_event_on_route"


def test_endpoint_inside_the_zone_is_unwinnable_and_skipped():
    scenarios, _ = brp.build([pair(3, (10.850, 106.750), (10.880, 106.750))], [EVENT_CROSSED], straight, snap, 3)
    assert scenarios == []


def test_template_values_are_rejected():
    _, report = brp.build([pair(4, (10.0, 106.0), (10.0, 106.0))], [EVENT_CROSSED], straight, snap, 3)
    assert report[0]["status"] == "invalid" and "outside" in report[0]["problems"][0]


def test_events_are_deduplicated_by_news_text():
    assert len(brp.events_from([EVENT_CROSSED, {**EVENT_CROSSED, "id": 8}])) == 1
