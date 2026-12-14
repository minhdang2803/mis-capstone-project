import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import hallucination_metric as hm  # noqa: E402

TEXT = "Chiều 10-9, đường Quốc Hương ngập 40cm, có đoạn nửa mét; cách đó 200 m là cầu Ông Đội."


def test_street_matches_ignoring_accents_and_prefix():
    t = hm.fold(TEXT)
    assert hm.street_ok("Quốc Hương", t)
    assert hm.street_ok("Đường Quốc Hương", t)
    assert not hm.street_ok("Huỳnh Tấn Phát", t)
    assert not hm.street_ok("Quốc Hư", t)  # a fragment of a word does not count
    assert hm.street_ok("Quốc", hm.fold("đường Quốc Hương Nam"))  # known limit: a whole-word prefix of a longer name counts


def test_depth_matches_cm_m_and_half_metre():
    assert hm.depth_ok(40, TEXT) and hm.depth_ok(50, TEXT) and hm.depth_ok(20000, TEXT)
    assert not hm.depth_ok(30, TEXT)


def test_time_status():
    t = hm.fold(TEXT)
    assert hm.time_status("chiều 10-9", t) == "ok"
    assert hm.time_status("chiều 11-9", t) == "fail"
    assert hm.time_status("buổi chiều", t) == "unchecked"


def test_wilson_interval():
    lo, hi = hm.wilson(1, 80)
    assert 0.001 < lo < 0.005 and 0.06 < hi < 0.07
    assert hm.wilson(0, 0) == (None, None)
