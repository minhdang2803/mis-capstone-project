"""Perception cache (RQ2): a hit skips Gemini, a miss or a damaged entry never breaks a run."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.agents import perception
from app.agents.perception import FloodHazardEntity, FloodNewsExtraction, traffic_perception_agent
from app.core.settings import settings
from app.services import perception_cache

NEWS = "Chiều 19-10, đường Trần Xuân Soạn ngập sâu 45cm do triều cường."


class FakeGemini:
    """Stands in for ChatGoogleGenerativeAI and counts how many times Gemini would be called."""
    calls = 0

    def __init__(self, *a, **k):
        pass

    def with_structured_output(self, schema):
        outer = self

        class _Extractor:
            def invoke(self, prompt):
                FakeGemini.calls += 1
                return FloodNewsExtraction(hazards=[FloodHazardEntity(street="Trần Xuân Soạn", depth_cm=45)])

        return _Extractor()


def fake_geocode(street, ward=None, district=None):
    return {"street": street, "lat": 10.74, "lon": 106.70, "radius_m": 350.0, "geocode_source": "test"}


@pytest.fixture
def env(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "GOOGLE_API_KEY", "test-key")
    monkeypatch.setattr(settings, "PERCEPTION_CACHE_DIR", str(tmp_path / "cache"))
    monkeypatch.setattr(perception, "ChatGoogleGenerativeAI", FakeGemini)
    monkeypatch.setattr(perception, "geocode_street", fake_geocode)
    FakeGemini.calls = 0
    perception_cache.reset_stats()
    return tmp_path


def run_agent():
    state = {"news_context": NEWS, "strict_perception": True, "logs": []}
    return traffic_perception_agent(state)


def test_disabled_cache_calls_gemini_every_time_and_writes_nothing(env, monkeypatch):
    monkeypatch.setattr(settings, "PERCEPTION_CACHE_ENABLED", False)
    run_agent()
    run_agent()
    assert FakeGemini.calls == 2
    assert not os.path.exists(settings.PERCEPTION_CACHE_DIR)
    assert perception_cache.STATS == {"hits": 0, "misses": 0, "stores": 0}


def test_second_call_is_served_from_cache_with_identical_result(env, monkeypatch):
    monkeypatch.setattr(settings, "PERCEPTION_CACHE_ENABLED", True)
    first = run_agent()
    second = run_agent()
    assert FakeGemini.calls == 1
    assert perception_cache.STATS == {"hits": 1, "misses": 1, "stores": 1}
    assert first["avoid_points"] == second["avoid_points"]
    assert second["perception_source"] == "gemini"
    assert any("[cache]" in line for line in second["logs"])


def test_cache_key_depends_on_model_and_prompt():
    assert perception_cache.cache_key("m", "p") == perception_cache.cache_key("m", "p")
    assert perception_cache.cache_key("m", "p") != perception_cache.cache_key("m2", "p")
    assert perception_cache.cache_key("m", "p") != perception_cache.cache_key("m", "p2")


def test_changed_model_is_a_miss(env, monkeypatch):
    monkeypatch.setattr(settings, "PERCEPTION_CACHE_ENABLED", True)
    run_agent()
    monkeypatch.setattr(settings, "GEMINI_MODEL", "another-model")
    run_agent()
    assert FakeGemini.calls == 2


@pytest.mark.parametrize("damage", ["not json", json.dumps({"key": "wrong", "extraction": {}}),
                                    json.dumps({"key": None, "extraction": "x"}),
                                    "null", "[]", "123"])  # valid JSON that is not an object
def test_damaged_entry_is_a_miss_and_is_repaired(env, monkeypatch, damage):
    monkeypatch.setattr(settings, "PERCEPTION_CACHE_ENABLED", True)
    run_agent()
    (entry,) = [f for f in os.listdir(settings.PERCEPTION_CACHE_DIR) if f.endswith(".json")]
    with open(os.path.join(settings.PERCEPTION_CACHE_DIR, entry), "w", encoding="utf-8") as f:
        f.write(damage)
    result = run_agent()
    assert FakeGemini.calls == 2
    assert len(result["avoid_points"]) == 1
    third = run_agent()  # the rewritten entry is valid again
    assert FakeGemini.calls == 2
    assert third["avoid_points"] == result["avoid_points"]


def test_entry_that_no_longer_fits_the_schema_is_a_miss(env, monkeypatch):
    monkeypatch.setattr(settings, "PERCEPTION_CACHE_ENABLED", True)
    run_agent()
    (entry,) = [f for f in os.listdir(settings.PERCEPTION_CACHE_DIR) if f.endswith(".json")]
    path = os.path.join(settings.PERCEPTION_CACHE_DIR, entry)
    data = json.load(open(path, encoding="utf-8"))
    data["extraction"] = {"hazards": [{"street": 123, "depth_cm": "not a number"}]}
    json.dump(data, open(path, "w", encoding="utf-8"))
    run_agent()
    assert FakeGemini.calls == 2
    assert perception_cache.STATS == {"hits": 0, "misses": 2, "stores": 2}


def test_unwritable_cache_dir_does_not_fail_the_run(env, monkeypatch, tmp_path):
    blocker = tmp_path / "file-not-dir"
    blocker.write_text("x")
    monkeypatch.setattr(settings, "PERCEPTION_CACHE_ENABLED", True)
    monkeypatch.setattr(settings, "PERCEPTION_CACHE_DIR", str(blocker / "sub"))
    result = run_agent()
    assert FakeGemini.calls == 1 and len(result["avoid_points"]) == 1
