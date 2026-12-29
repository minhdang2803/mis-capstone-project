"""Text rules of scripts/build_extended.py (no network)."""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import build_extended as be


def test_accents_must_match():
    assert be.clean_streets(["Phan Anh"], "Người dân phản ánh tình trạng ngập") == []
    assert be.clean_streets(["Phan Anh"], "Đường Phan Anh ngập sâu") == ["Phan Anh"]


def test_wards_and_cut_off_names_are_dropped():
    assert be.clean_streets(["Linh Đông"], "Ngập tại P.Linh Đông, Thủ Đức") == []
    assert be.clean_streets(["Nguyễn Tất"], "đường Nguyễn Tất Thành ngập") == ["Nguyễn Tất Thành"]


def test_explicit_date():
    pub = dt.date(2021, 6, 8)
    assert be.explicit_date("Chiều 21.5, TP.HCM mưa to", pub) == dt.date(2021, 5, 21)
    assert be.explicit_date("ngập từ 0,4 đến 0,6 m", pub) is None


def test_hard_needs_two_close_zones():
    a = {"lat": 10.80, "lon": 106.70, "radius_m": 350}
    near, far = {**a, "lat": 10.81}, {**a, "lat": 10.85}
    assert be.is_hard([a, near]) and not be.is_hard([a, far]) and not be.is_hard([a])
