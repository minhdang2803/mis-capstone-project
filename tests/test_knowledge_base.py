"""Offline tests for the RQ3 knowledge base and its Perception hook (no network, no Gemini)."""
import json
from datetime import datetime, timedelta, timezone

import pytest

from app.agents.perception import traffic_perception_agent
from app.core.settings import settings
from app.services import knowledge_base as kb

T0 = datetime(2026, 12, 14, 8, 0, tzinfo=timezone.utc)


def hz(street, lat=10.85, lon=106.75, reason="mưa lớn", radius=350.0):
    return {"street": street, "lat": lat, "lon": lon, "radius_m": radius, "reason": reason,
            "depth_cm": 30, "severity": "ngập sâu", "ward": "Linh Đông", "district": "TP Thủ Đức"}


def approved(base, street, now=T0, reliability=2, **kw):
    e = base.add_pending(hz(street, **kw), posted_at=now.isoformat(), source_url="https://example.test/a")
    base.approve(e.id, "tester", reliability, now)
    return e


def test_fold_key_keeps_the_surnames_duong_pho_tuyen():
    assert kb.fold_key("Dương Đình Hội") == "duong dinh hoi"
    assert kb.fold_key("Đường Dương Văn Cam") == kb.fold_key("duong Duong Van Cam") == "duong van cam"
    assert kb.fold_key("tuyến đường Quốc Hương") == "quoc huong"
    assert kb.fold_key("Phó Đức Chính") == "pho duc chinh" and kb.fold_key("Phố Huế") == "hue"
    assert kb.fold_key("Duong Nguyen Van Linh") == "nguyen van linh"


def test_fold_key_ignores_accents_case_and_prefix():
    assert kb.fold_key("Đường Lý Tế Xuyên") == kb.fold_key("ly te xuyen") == "ly te xuyen"


def test_pending_and_rejected_entries_never_reach_a_query(tmp_path):
    base = kb.KnowledgeBase(str(tmp_path / "kb.jsonl"))
    p = base.add_pending(hz("Quốc Hương"), T0.isoformat())
    r = base.add_pending(hz("Đinh Bộ Lĩnh"), T0.isoformat())
    base.reject(r.id, "tester", T0)
    assert not base.lookup(["Quốc Hương"], T0).hit
    assert not base.lookup(["Đinh Bộ Lĩnh"], T0).hit
    base.approve(p.id, "tester", 2, T0)
    assert base.lookup(["Quốc Hương"], T0).hit


def test_entries_expire_with_the_ttl_of_their_cause(tmp_path):
    base = kb.KnowledgeBase(str(tmp_path / "kb.jsonl"))
    approved(base, "Quốc Hương", reason="mưa lớn")
    approved(base, "Nguyễn Hữu Cảnh", reason="triều cường dâng cao")
    after_7h = T0 + timedelta(hours=7)
    assert not base.lookup(["Quốc Hương"], after_7h).hit            # rain: 6 h
    assert base.lookup(["Nguyễn Hữu Cảnh"], after_7h).hit            # tide: 12 h
    assert not base.lookup(["Nguyễn Hữu Cảnh"], T0 + timedelta(hours=13)).hit
    assert base.lookup(["Quốc Hương"], T0 + timedelta(hours=5, minutes=59)).hit


def test_a_query_is_a_hit_only_when_every_street_is_covered(tmp_path):
    base = kb.KnowledgeBase(str(tmp_path / "kb.jsonl"))
    approved(base, "Quốc Hương")
    res = base.lookup(["Quốc Hương", "Đinh Bộ Lĩnh"], T0)
    assert not res.hit and res.hazards == [] and res.missing == ["dinh bo linh"]
    assert not base.lookup([], T0).hit  # no street found: never a hit


def test_reliability_filter_and_newest_report_wins(tmp_path):
    base = kb.KnowledgeBase(str(tmp_path / "kb.jsonl"))
    approved(base, "Quốc Hương", reliability=3)
    assert not base.lookup(["Quốc Hương"], T0).hit                   # level 3 is below the default cut-off (2)
    approved(base, "Quốc Hương", now=T0, reliability=2, lat=10.81)
    approved(base, "Quốc Hương", now=T0 + timedelta(hours=1), reliability=2, lat=10.82)
    res = base.lookup(["Quốc Hương"], T0 + timedelta(hours=2))
    assert res.hit and res.hazards[0]["lat"] == 10.82


def test_hazard_shape_matches_what_perception_builds(tmp_path):
    base = kb.KnowledgeBase(str(tmp_path / "kb.jsonl"))
    approved(base, "Quốc Hương", lat=10.8, lon=106.7, radius=300.0)
    h = base.lookup(["Quốc Hương"], T0).hazards[0]
    assert (h["street"], h["lat"], h["lon"], h["radius_m"]) == ("Quốc Hương", 10.8, 106.7, 300.0)
    assert h["geocode_source"] == "kb" and h["severity"] == "ngập sâu"


def test_save_load_roundtrip_and_broken_lines_are_skipped(tmp_path):
    path = tmp_path / "kb.jsonl"
    base = kb.KnowledgeBase(str(path))
    e = approved(base, "Quốc Hương")
    base.save()
    with open(path, "a", encoding="utf-8") as f:
        f.write("not json\n" + json.dumps({"unexpected": 1}) + "\n")
    again = kb.KnowledgeBase(str(path))
    assert [x.id for x in again.entries] == [e.id] and again.lookup(["Quốc Hương"], T0).hit
    assert kb.KnowledgeBase(str(tmp_path / "missing.jsonl")).entries == []  # missing file = empty KB


def test_rule_extractor_finds_a_street_in_a_flood_sentence():
    streets = kb.extract_query_streets("Mưa lớn khiến đường Quốc Hương ngập sâu chiều nay, TPHCM.")
    assert "Quốc Hương" in streets


def test_rule_extractor_reads_a_list_without_a_flood_keyword_and_drops_parentheses():
    # no "ngập" in the sentence, a "như:" list, and "(quận …)" asides between the names
    text = "Nhiều tuyến đường như: Sinco, Lê Cơ (quận Bình Tân), Phan Văn Hớn (Quận 12) và Phạm Văn Chiêu nước lênh láng."
    assert kb.extract_query_streets(text) == ["Sinco", "Lê Cơ", "Phan Văn Hớn", "Phạm Văn Chiêu"]


def test_rule_extractor_unfolds_a_list_after_a_noun_and_a_colon():
    text = "Các tuyến đường như: đường Lê Văn Thọ, Phan Huy Ích, Kha Vạn Cân…"
    assert kb.extract_query_streets(text) == ["Lê Văn Thọ", "Phan Huy Ích", "Kha Vạn Cân"]


def test_collector_still_reads_only_flood_sentences_by_default():
    from app.ingestion import news_collector as nc
    sents = ["Đường Quốc Hương đông xe.", "Mưa lớn, đường Nguyễn Xí ngập."]
    assert nc.find_streets(sents, []) == ["Nguyễn Xí"]
    assert nc.find_streets(sents, [], flood_only=False) == ["Quốc Hương", "Nguyễn Xí"]


def test_lookup_still_misses_when_a_named_street_is_not_in_the_kb(tmp_path, monkeypatch):
    base = kb.KnowledgeBase(str(tmp_path / "kb.jsonl"))
    base.approve(base.add_pending({"street": "Quốc Hương", "lat": 10.8055, "lon": 106.73, "radius_m": 350},
                                  T0.isoformat()).id, "t", 2, T0)
    streets = kb.extract_query_streets("Mưa lớn làm đường Quốc Hương và đường Song Hành ngập nặng.")
    assert "Quốc Hương" in streets and len(streets) == 2
    assert not base.lookup(streets, T0).hit  # an unknown street goes to Perception, not silently ignored


# --- the Perception hook ---------------------------------------------------------------------

@pytest.fixture
def state():
    return {"scenario_id": 1, "user_query": "", "news_context": "Mưa lớn khiến đường Quốc Hương ngập sâu, TPHCM.",
            "origin": [10.77, 106.69], "destination": [10.73, 106.72], "perceived_hazards": [], "avoid_points": [],
            "current_route": None, "reflection_count": 0, "max_reflections": 2, "is_safe": False, "violations": [],
            "waypoints": [], "logs": [], "should_retry": False, "detours": {}, "history": [], "best_attempt": None,
            "perception_source": "none", "strict_perception": False, "detour_strategy": "ring"}


@pytest.fixture
def kb_file(tmp_path, monkeypatch):
    path = tmp_path / "kb.jsonl"
    monkeypatch.setattr(settings, "KB_PATH", str(path))
    monkeypatch.setattr(settings, "GOOGLE_API_KEY", "")  # no Gemini in tests
    monkeypatch.setattr(kb, "_KB", None)
    base = kb.KnowledgeBase(str(path))
    now = datetime.now(timezone.utc)
    approved(base, "Quốc Hương", now=now, lat=10.823, lon=106.656)
    base.save()
    return path


def test_flag_off_leaves_perception_exactly_as_before(state, kb_file, monkeypatch):
    monkeypatch.setattr(settings, "KB_ENABLED", False)
    out = traffic_perception_agent(state)
    assert out["perception_source"] == "gazetteer_fallback"
    assert all(h.get("geocode_source") != "kb" for h in out["avoid_points"])


def test_flag_on_hit_skips_the_llm_and_uses_the_stored_hazard(state, kb_file, monkeypatch):
    monkeypatch.setattr(settings, "KB_ENABLED", True)
    out = traffic_perception_agent(state)
    assert out["perception_source"] == "kb"
    assert [(h["street"], h["lat"], h["lon"]) for h in out["avoid_points"]] == [("Quốc Hương", 10.823, 106.656)]
    assert out["perceived_hazards"] == out["avoid_points"]


def test_flag_on_miss_takes_the_normal_path(state, kb_file, monkeypatch):
    monkeypatch.setattr(settings, "KB_ENABLED", True)
    state["news_context"] = "Mưa lớn khiến đường Quốc Hương và đường Đinh Bộ Lĩnh ngập sâu, TPHCM."
    out = traffic_perception_agent(state)
    assert out["perception_source"] == "gazetteer_fallback"  # Đinh Bộ Lĩnh is not in the KB: no mixing


def test_a_broken_kb_file_cannot_fail_a_run(state, tmp_path, monkeypatch):
    bad = tmp_path / "kb.jsonl"
    bad.write_text("garbage\n", encoding="utf-8")
    monkeypatch.setattr(settings, "KB_PATH", str(bad))
    monkeypatch.setattr(settings, "KB_ENABLED", True)
    monkeypatch.setattr(settings, "GOOGLE_API_KEY", "")
    monkeypatch.setattr(kb, "_KB", None)
    assert traffic_perception_agent(state)["perception_source"] == "gazetteer_fallback"


# --- realtime corridor mode ------------------------------------------------------------------

def test_corridor_distance_is_zero_on_the_segment_and_grows_away_from_it():
    a, b = (10.80, 106.70), (10.80, 106.80)
    assert kb.corridor_distance_m((10.80, 106.75), a, b) < 1.0
    d_north = kb.corridor_distance_m((10.81, 106.75), a, b)
    assert 1000 < d_north < 1200                        # 0.01 degree of latitude is about 1.1 km
    assert kb.corridor_distance_m((10.80, 106.60), a, b) > 10000   # beyond the end: distance to the end point


def test_near_returns_live_hazards_in_the_corridor_and_drops_expired_ones(tmp_path):
    base = kb.KnowledgeBase(str(tmp_path / "kb.jsonl"))
    approved(base, "Quốc Hương", lat=10.8005, lon=106.75)    # on the corridor
    approved(base, "Xa Xôi", lat=10.90, lon=106.75)          # about 11 km off
    o, d = (10.80, 106.70), (10.80, 106.80)
    got = base.near(o, d, T0)
    assert [h["street"] for h in got] == ["Quốc Hương"]
    assert base.near(o, d, T0 + timedelta(hours=7)) == []     # expired: the route returns to normal


# --- the offline RQ3 experiments (scripts/run_rq3_kb.py) --------------------------------------

def test_expiry_experiment_invariants_hold_on_the_real_scenarios():
    import argparse
    import os
    import sys

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    sys.path.insert(0, os.path.join(root, "scripts"))
    import run_rq3_kb as rq3

    args = argparse.Namespace(scenarios=os.path.join(root, "data", "scenarios_v2.json"), margin_m=1000.0)
    res = rq3.expiry(args)
    assert res["invisible_before_approval"] == res["n"] and res["gone_after_ttl"] == res["n"]
    assert res["gt_hazards_returned_after_approval"] <= res["gt_hazards_total"]


def test_hitrate_leave_one_event_out_never_exceeds_the_self_seeded_rate():
    import argparse
    import os
    import sys

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    sys.path.insert(0, os.path.join(root, "scripts"))
    import run_rq3_kb as rq3

    args = argparse.Namespace(scenarios=os.path.join(root, "data", "scenarios_v2.json"),
                              candidates=os.path.join(root, "data", "news_candidates.json"))
    res = rq3.hitrate(args)
    assert res["hit_leave_one_event_out"] <= res["hit_self_seeded"] <= res["n"] == 42


# --- checks run when a hazard is added ---------------------------------------------------------

def test_validate_hazard_flags_each_problem():
    ok = hz("Quốc Hương", lat=10.85, lon=106.75)
    assert kb.validate_hazard(ok, "Mưa lớn làm đường Quốc Hương ngập sâu.") == []
    assert "empty street" in kb.validate_hazard({**ok, "street": " "})
    assert "coordinates outside Ho Chi Minh City" in kb.validate_hazard({**ok, "lat": 21.03, "lon": 105.85})
    assert "missing or invalid coordinates" in kb.validate_hazard({"street": "A"})
    assert any("radius" in p for p in kb.validate_hazard({**ok, "radius_m": 5000}))
    assert "street name not in the source text" in kb.validate_hazard(ok, "Mưa lớn làm đường Đinh Bộ Lĩnh ngập.")
    assert kb.validate_hazard(ok) == []   # no source text given: the text check is skipped


def test_add_pending_refuses_a_hazard_that_fails_and_stores_nothing(tmp_path):
    base = kb.KnowledgeBase(str(tmp_path / "kb.jsonl"))
    with pytest.raises(kb.KBValidationError) as err:
        base.add_pending(hz("Huỳnh Tấn Phát"), T0.isoformat(), source_text="Ngập từ cầu Ông Đội đến đường Hoàng Quốc Việt.")
    assert "street name not in the source text" in err.value.problems and base.entries == []
    base.add_pending(hz("Hoàng Quốc Việt"), T0.isoformat(), source_text="Ngập từ cầu Ông Đội đến đường Hoàng Quốc Việt.")
    assert len(base.entries) == 1


def test_radius_zero_is_refused_and_only_a_missing_radius_takes_the_default():
    assert any("radius" in p for p in kb.validate_hazard(hz("Lý Tế Xuyên", radius=0)))
    assert any("radius" in p for p in kb.validate_hazard(hz("Lý Tế Xuyên", radius=-5)))
    h = hz("Lý Tế Xuyên")
    h.pop("radius_m")
    assert kb.validate_hazard(h) == []
    base = kb.KnowledgeBase("/nonexistent/kb.jsonl")
    assert base.add_pending(h, posted_at=T0.isoformat()).radius_m == settings.DEFAULT_HAZARD_RADIUS_M
    with pytest.raises(kb.KBValidationError):
        base.add_pending(hz("Lý Tế Xuyên", radius=0), posted_at=T0.isoformat())


def test_a_naive_now_is_read_as_utc_instead_of_failing(tmp_path):
    base = kb.KnowledgeBase(str(tmp_path / "kb.jsonl"))
    approved(base, "Lý Tế Xuyên")
    naive = (T0 + timedelta(hours=1)).replace(tzinfo=None)
    assert [e.street for e in base.live_entries(naive)] == ["Lý Tế Xuyên"]
    assert base.lookup(["Lý Tế Xuyên"], naive).hit
    assert base.lookup(["Lý Tế Xuyên"], (T0 + timedelta(hours=7)).replace(tzinfo=None)).hit is False  # past the 6 h TTL


def test_a_line_with_a_malformed_time_or_status_is_skipped_not_fatal(tmp_path):
    path = tmp_path / "kb.jsonl"
    base = kb.KnowledgeBase(str(path))
    approved(base, "Lý Tế Xuyên")
    base.save()
    good = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
    bad_time = dict(good, id="bad1", expires_at="not a time")
    bad_status = dict(good, id="bad2", review_status="maybe")
    bad_number = dict(good, id="bad3", lat="x")
    with open(path, "a", encoding="utf-8") as f:
        for row in (bad_time, bad_status, bad_number):
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    reloaded = kb.KnowledgeBase(str(path))
    assert [e.id for e in reloaded.entries] == [good["id"]]
    assert reloaded.lookup(["Lý Tế Xuyên"], T0 + timedelta(hours=1)).hit  # the good line still answers


def test_get_kb_reloads_when_the_file_is_replaced(tmp_path, monkeypatch):
    path = tmp_path / "kb.jsonl"
    monkeypatch.setattr(settings, "KB_PATH", str(path))
    monkeypatch.setattr(kb, "_KB", None)
    assert kb.get_kb().entries == []                      # file does not exist yet
    base = kb.KnowledgeBase(str(path))
    approved(base, "Lý Tế Xuyên")
    base.save()                                           # atomic replace by another writer (the reviewer)
    assert [e.street for e in kb.get_kb().entries] == ["Lý Tế Xuyên"]
    approved(base, "Hiệp Bình")
    base.save()
    assert {e.street for e in kb.get_kb().entries} == {"Lý Tế Xuyên", "Hiệp Bình"}


def test_two_character_road_codes_are_kept_for_a_lookup_but_not_by_the_collector():
    text = "Những tuyến đường như Nguyễn Hữu Cảnh, D2, Nguyễn Xí ngập nặng."
    assert "D2" in kb.extract_query_streets(text)
    from app.ingestion import news_collector as nc
    sents = nc.sentences(["Mưa lớn làm tuyến đường Nguyễn Hữu Cảnh, D2, Nguyễn Xí ngập nặng."])
    assert "D2" not in nc.find_streets(sents, [])                       # collector default: unchanged
    assert "D2" in nc.find_streets(sents, [], flood_only=False)
