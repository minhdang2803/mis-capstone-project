"""Offline tests for scripts/run_rq3_e2_replay.py: no Gemini, no network (Perception is faked or never reached)."""
import importlib.util
import json
import os

import pytest

from app.agents import perception as P
from app.core.settings import settings

_SPEC = importlib.util.spec_from_file_location(
    "run_rq3_e2_replay", os.path.join(os.path.dirname(__file__), "..", "scripts", "run_rq3_e2_replay.py"))
E2 = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(E2)


def art(aid, day, group, streets, excerpt, month=6):
    return {"id": aid, "published_date": f"{day:02d}/{month:02d}/2026", "event_group": group, "streets": streets,
            "excerpt": excerpt, "url": f"https://example.test/{aid}", "outlet": "T"}


def zone(street, lat=10.80, lon=106.70):
    return {"street": street, "lat": lat, "lon": lon, "radius_m": 350.0, "reason": "mưa"}


def test_articles_are_sorted_by_date_then_id():
    path_rows = [art("B", 2, "g2", [], "x"), art("A", 2, "g2", [], "y"), art("C", 1, "g1", [], "z")]
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(path_rows, f)
    try:
        assert [a["id"] for a in E2.load_articles(f.name)] == ["C", "A", "B"]
    finally:
        os.unlink(f.name)


def test_window_pairs_split_by_event_group():
    arts = [  # three articles: two on one day, one two days later
        dict(art("A", 1, "g1", [], "a"), t=E2.parse_posted("01/06/2026")),
        dict(art("B", 1, "g1", [], "b"), t=E2.parse_posted("01/06/2026")),
        dict(art("C", 3, "g2", [], "c"), t=E2.parse_posted("03/06/2026")),
    ]
    w = E2.window_pairs(arts)
    assert w["6h"] == {"pairs": 1, "same_event_group": 1, "different_event_group": 0}
    assert w["24h"]["pairs"] == 1
    assert w["72h"] == {"pairs": 3, "same_event_group": 1, "different_event_group": 2}


@pytest.fixture
def replay():
    # A and B: one event, same day. C: another event, 2 days later. Streets sit inside Ho Chi Minh City.
    arts = [
        dict(art("A", 1, "g1", ["Quốc Hương"], "Mưa lớn làm đường Quốc Hương ngập sâu."), t=E2.parse_posted("01/06/2026")),
        dict(art("B", 1, "g1", ["Đinh Bộ Lĩnh", "Nguyễn Xí"], "Đường Đinh Bộ Lĩnh ngập nặng."), t=E2.parse_posted("01/06/2026")),
        dict(art("C", 3, "g2", ["Lê Lợi"], "Đường Lê Lợi ngập cục bộ."), t=E2.parse_posted("03/06/2026")),
    ]
    ext = {"A": [zone("Quốc Hương", 10.8055, 106.73)], "B": [zone("Đinh Bộ Lĩnh", 10.80, 106.71)],
           "C": [zone("Lê Lợi", 10.7735, 106.70)]}
    gaz = [{"street": "Quốc Hương", "lat": 10.8055, "lon": 106.73, "radius_m": 350.0},
           {"street": "Nguyễn Văn Linh", "lat": 10.73, "lon": 106.70, "radius_m": 350.0}]
    return arts, E2.run_conditions(arts, ext, gaz), ext


def cond(res, aid, name):
    return next(r for r in res["rows"] if r["id"] == aid)["conditions"][name]


def test_c0_c1_hold_only_the_articles_own_zones(replay):
    _, res, _ = replay
    for aid in "ABC":
        m = cond(res, aid, "C0_C1")
        assert m["n_zones"] == 1 and m["n_stale"] == 0


def test_old_zone_from_another_event_is_stale_only_while_not_expired(replay):
    _, res, _ = replay
    # C comes 48 h after A and B and is a different event: TTL 72 h and no-expiry still hold their zones, 6/12 do not
    assert cond(res, "C", "C2_ttl72h")["n_stale"] == 2
    assert cond(res, "C", "C2_no_expiry")["n_stale"] == 2
    assert cond(res, "C", "C2_ttl6h")["n_stale"] == 0
    assert cond(res, "C", "C2_ttl12h")["n_stale"] == 0


def test_zone_of_the_same_event_is_not_stale(replay):
    _, res, _ = replay
    b = cond(res, "B", "C2_ttl6h")  # A is posted at the same time and shares B's event
    assert b["n_kb_zones"] == 1 and b["n_stale"] == 0


def test_a_zone_for_a_street_the_article_names_is_not_stale(replay):
    arts, _, ext = replay
    arts = arts + [dict(art("D", 3, "g3", ["Quốc Hương"], "Đường Quốc Hương lại ngập."), t=E2.parse_posted("03/06/2026"))]
    ext = dict(ext, D=[])  # Perception found nothing for D
    res = E2.run_conditions(arts, ext, [])
    d = cond(res, "D", "C2_ttl72h")
    assert d["n_kb_zones"] >= 1
    assert all(s["street"] != "Quốc Hương" for s in d["stale"])  # Quốc Hương belongs to D
    assert d["missed_named"] == []  # the KB supplied what extraction missed
    assert cond(res, "D", "C0_C1")["missed_named"] == ["quoc huong"]


def test_missed_counts_named_streets_and_listed_streets_separately(replay):
    _, res, _ = replay
    b = cond(res, "B", "C0_C1")
    assert b["n_named"] == 1 and b["missed_named"] == []           # "Đinh Bộ Lĩnh" is named and found
    assert b["n_listed"] == 2 and b["missed_listed"] == ["nguyen xi"]  # "Nguyễn Xí" is listed, not in the excerpt


def test_gazetteer_is_static_and_its_other_points_count_as_not_from_the_article(replay):
    _, res, _ = replay
    g = cond(res, "A", "gazetteer_static")
    assert g["n_zones"] == 2 and g["n_stale"] == 1 and g["stale"][0]["street"] == "Nguyễn Văn Linh"
    assert cond(res, "B", "gazetteer_static")["missed_named"] == ["dinh bo linh"]


def test_kb_hit_needs_an_unexpired_entry_for_every_street(replay):
    arts, _, ext = replay
    arts = arts + [dict(art("D", 1, "g1", ["Quốc Hương"], "Đường Quốc Hương vẫn ngập."), t=E2.parse_posted("01/06/2026")),
                   dict(art("E", 3, "g4", ["Quốc Hương"], "Đường Quốc Hương lại ngập."), t=E2.parse_posted("03/06/2026"))]
    ext = dict(ext, D=[], E=[])
    res = E2.run_conditions(arts, ext, [])
    assert cond(res, "D", "C2_ttl6h")["kb_hit"] is True      # A posted the same moment, TTL not over
    assert cond(res, "E", "C2_ttl6h")["kb_hit"] is False     # 48 h later, expired
    assert cond(res, "E", "C2_ttl72h")["kb_hit"] is True
    assert cond(res, "E", "C2_no_expiry")["kb_hit"] is True


def test_entries_the_ingest_checks_reject_are_counted_not_stored():
    a = dict(art("A", 1, "g1", ["Quốc Hương"], "Mưa làm đường Quốc Hương ngập."), t=E2.parse_posted("01/06/2026"))
    res = E2.run_conditions([a], {"A": [zone("Phố Không Có Trong Tin")]}, [])
    assert res["kb_rejected_at_ingest"]["C2_ttl6h"] == 1


def test_summary_counts_hits_and_calls(replay):
    arts, res, _ = replay
    s = E2.summarise(res["rows"], len({a["excerpt"] for a in arts}))
    assert s["C2_ttl72h"]["queries"] == 3 and s["C2_ttl72h"]["queries_with_stale"] == 1
    assert s["C2_ttl72h"]["kb_hits"] + s["C2_ttl72h"]["gemini_calls_still_needed"] == 3
    assert s["_gemini_calls_without_kb"] == {"C0": 3, "C1": 3}


# --- Gemini gating ---------------------------------------------------------------------------

def _write_candidates(tmp_path, n=3):
    rows = [art(f"N{i}", i + 1, f"g{i}", ["Quốc Hương"], f"Mưa lớn làm đường Quốc Hương ngập, lần {i}.") for i in range(n)]
    p = tmp_path / "cand.json"
    p.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return str(p)


def test_dry_run_counts_cache_misses_and_calls_nothing(tmp_path, capsys, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("a dry run must not reach Gemini")
    monkeypatch.setattr(P, "invoke_with_retry", boom)  # the probe replaces it; this proves it is never the real one
    cands, cache = _write_candidates(tmp_path), tmp_path / "cache"
    cache.mkdir()
    out = tmp_path / "out.json"
    r = E2.main(["--candidates", cands, "--cache-dir", str(cache), "--out", str(out)])
    assert len(r["need"]) == 3 and not out.exists()
    # store one extraction under its real key: the dry run must now need one call fewer
    arts = E2.load_articles(cands)
    probe = E2.probe_cache(arts, str(cache))
    key = probe[arts[0]["id"]]["key"]
    (cache / f"{key}.json").write_text(json.dumps({"key": key, "model": "m", "extraction": {"hazards": []}}), encoding="utf-8")
    r = E2.main(["--candidates", cands, "--cache-dir", str(cache), "--out", str(out)])
    assert len(r["need"]) == 2
    assert "Gemini calls a real run needs: 2" in capsys.readouterr().out
    assert settings.GOOGLE_API_KEY != "dry-run"  # the probe restored the settings


def test_refuses_to_overwrite_an_existing_out_file(tmp_path):
    out = tmp_path / "out.json"
    out.write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit):
        E2.main(["--candidates", _write_candidates(tmp_path), "--cache-dir", str(tmp_path / "c"), "--out", str(out)])


def test_execute_refuses_when_the_need_exceeds_the_cap_before_any_call(tmp_path):
    called = []
    with pytest.raises(SystemExit):
        E2.main(["--candidates", _write_candidates(tmp_path, 3), "--cache-dir", str(tmp_path / "c"),
                 "--out", str(tmp_path / "o.json"), "--execute", "--max-calls", "2"],
                perceive_factory=lambda *a: called.append(1))
    assert called == []


def test_call_counter_stops_at_the_cap_and_disables_client_retries(tmp_path, monkeypatch):
    calls, chats = [], []

    class FakeChat:
        def __init__(self, **kw):
            chats.append(kw)

        def with_structured_output(self, _schema):
            return self

        def invoke(self, _prompt):
            calls.append(1)
            return P.FloodNewsExtraction(hazards=[])

    seen_retries = []

    def fake_retry(fn, *a, retries=4, **k):
        seen_retries.append(retries)
        return fn(*a, **k)

    for obj, name, val in [(P, "ChatGoogleGenerativeAI", FakeChat), (P, "invoke_with_retry", fake_retry),
                           (P, "geocode_street", lambda *a, **k: None), (settings, "GOOGLE_API_KEY", "fake"),
                           (settings, "PERCEPTION_CACHE_ENABLED", False), (settings, "PERCEPTION_CACHE_DIR", ""),
                           (settings, "KB_ENABLED", True)]:
        monkeypatch.setattr(obj, name, val)  # registers the old value, so the test leaves no trace
    counter = {"calls": 0}
    perceive = E2.make_real_perceive(str(tmp_path / "cache"), 2, counter)
    perceive("Mưa làm đường Quốc Hương ngập, lần 1.", "a")
    perceive("Mưa làm đường Quốc Hương ngập, lần 2.", "b")
    with pytest.raises(E2.GeminiCapReached):
        perceive("Mưa làm đường Quốc Hương ngập, lần 3.", "c")
    assert counter["calls"] == 2 and len(calls) == 2          # the third call was never made
    assert seen_retries == [0, 0, 0] and all(c["max_retries"] == 0 for c in chats)
    assert settings.KB_ENABLED is False                        # Perception must not read the KB in E2
    # a repeat of an answered text is served from the cache and costs nothing, even at the cap
    perceive("Mưa làm đường Quốc Hương ngập, lần 1.", "a2")
    assert counter["calls"] == 2 and len(calls) == 2


def test_newest_per_street_counts_a_street_once():
    """Two articles naming the same street leave one KB zone for it, the later one (first run counted 80 stale zones on 51 streets)."""
    base = E2.new_kb()
    owner = {}
    E2._store(base, dict(art("A", 1, "g1", ["Nguyễn Hữu Cảnh"], "Đường Nguyễn Hữu Cảnh ngập"), t=E2.parse_posted("01/06/2026")), [zone("Nguyễn Hữu Cảnh")], "2999-01-01T00:00:00+07:00", None, owner)
    E2._store(base, dict(art("B", 5, "g2", ["Nguyễn Hữu Cảnh"], "Đường Nguyễn Hữu Cảnh ngập"), t=E2.parse_posted("05/06/2026")), [zone("Nguyễn Hữu Cảnh")], "2999-01-01T00:00:00+07:00", None, owner)
    raw = base.live_entries(E2.parse_posted("20/06/2026"))
    assert len(raw) == 2
    kept = E2._newest_per_street(raw)
    assert len(kept) == 1 and kept[0].posted_at.startswith("2026-06-05")


def test_a_kb_zone_for_a_street_the_article_itself_extracted_is_not_added_twice():
    """Second half of the dedup fix: A stored Quoc Huong; D (later, another event) extracts Quoc Huong itself. The set must
    hold it once (D's own zone), so no KB zone, no stale zone, and n_zones equals the number of own zones."""
    arts = [dict(art("A", 1, "g1", ["Quốc Hương"], "Mưa lớn làm đường Quốc Hương ngập sâu."), t=E2.parse_posted("01/06/2026")),
            dict(art("D", 2, "g2", ["Quốc Hương"], "Đường Quốc Hương lại ngập."), t=E2.parse_posted("02/06/2026"))]
    ext = {"A": [zone("Quốc Hương", 10.8055, 106.73)], "D": [zone("Quốc Hương", 10.8055, 106.73)]}
    res = E2.run_conditions(arts, ext, [])
    for c in ("C2_ttl72h", "C2_no_expiry"):
        d = cond(res, "D", c)
        assert d["n_kb_zones"] == 0 and d["n_zones"] == 1 and d["n_stale"] == 0, c
