"""
Direct grounding check of what Perception extracted (thầy's comment 9, hallucination). No Gemini, no network.

Replays Perception against the Perception cache (dummy key, strict mode, geocoding stubbed), so a cache miss stops
the run, then checks every cached hazard against the news text it came from:
  street    the street name appears in the text (accent- and case-insensitive, whole word, "đường" prefix ignored);
  ward      the ward name appears in the text (only hazards that carry a ward);
  depth     the depth in cm matches a "<n> cm"/"<n> m" measure in the text, or "nửa mét" = 50 (only hazards with a depth);
  time      every number-bearing token of time_window (17h30, 19/10, ...) appears in the text; a time_window
            with no digits cannot be checked automatically and is counted apart.
A value that fails is NOT automatically a hallucination (an abbreviation or a conversion can fail the check);
the failing rows are printed for a person to read. Street rates carry Wilson 95% intervals, per hazard and per scenario.

Usage:
  .venv/bin/python scripts/hallucination_metric.py --cache-dir .perception_cache_rq2 --out data/hallucination_cached_20261215.json
Never overwrites --out. The cache holds the proposed system only (42 scenarios); other systems are not covered.
"""
import argparse
import json
import math
import os
import re
import sys
import unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)


def fold(s):
    s = unicodedata.normalize("NFD", (s or "").lower().replace("đ", "d"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s).strip()


def strip_prefix(s, prefixes):
    for p in prefixes:
        if s.startswith(p + " "):
            return s[len(p) + 1:]
    return s


def contains(needle, hay):
    return bool(needle) and re.search(rf"(?<!\w){re.escape(needle)}(?!\w)", hay) is not None


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 4), round(c + h, 4))


def depths_in_text_cm(text):
    """Every depth measure in the text, in cm: '40cm', '40 cm', '0,5 m', '1m', plus 'nửa mét' = 50."""
    t = fold(text)
    out = []
    for num, unit in re.findall(r"(\d+(?:[.,]\d+)?)\s*(cm|m)\b", t):
        v = float(num.replace(",", "."))
        out.append(v if unit == "cm" else v * 100.0)
    if "nua met" in t:
        out.append(50.0)
    return out


def street_ok(street, text_f):
    return contains(strip_prefix(fold(street), ("duong", "pho", "tuyen")), text_f)


def ward_ok(ward, text_f):
    w = strip_prefix(fold(ward), ("phuong", "xa", "thi tran"))
    return contains(w, text_f) or contains(fold(ward), text_f)


def depth_ok(depth_cm, text):
    return any(abs(depth_cm - v) <= 1.0 for v in depths_in_text_cm(text))


def time_status(tw, text_f):
    """'ok', 'fail' or 'unchecked' (no digit in time_window)."""
    toks = [fold(t) for t in re.split(r"[\s,;]+", tw or "") if re.search(r"\d", t)]
    if not toks:
        return "unchecked"
    return "ok" if all(contains(t, text_f) or t in text_f for t in toks) else "fail"


def check_hazard(h, text):
    text_f = fold(text)
    row = {"street": h["street"], "street_ok": street_ok(h["street"], text_f)}
    if h.get("ward"):
        row["ward"] = h["ward"]
        row["ward_ok"] = ward_ok(h["ward"], text_f)
    if h.get("depth_cm") is not None:
        row["depth_cm"] = h["depth_cm"]
        row["depth_ok"] = depth_ok(float(h["depth_cm"]), text)
    if h.get("time_window"):
        row["time_window"] = h["time_window"]
        row["time_status"] = time_status(h["time_window"], text_f)
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scenarios", default=os.path.join(ROOT, "data", "scenarios_v2.json"))
    ap.add_argument("--cache-dir", default=os.path.join(ROOT, ".perception_cache_rq2"))
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    if args.out and os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")

    from app.core.settings import settings
    settings.PERCEPTION_CACHE_ENABLED = True
    settings.PERCEPTION_CACHE_DIR = args.cache_dir
    settings.GOOGLE_API_KEY = "cache-only"
    from app.agents import perception

    captured = {}
    real_load = perception.perception_cache.load

    def spy(model, prompt):
        out = real_load(model, prompt)
        captured["extraction"] = out
        return out

    perception.perception_cache.load = spy
    perception.geocode_street = lambda name, ward=None, district=None: {"street": name, "lat": 10.8, "lon": 106.7,
                                                                       "radius_m": 350.0}
    with open(args.scenarios, encoding="utf-8") as f:
        scenarios = json.load(f)

    rows = []
    for sc in scenarios:
        captured.clear()
        state = {"scenario_id": sc["id"], "user_query": "", "news_context": sc["news_context"], "origin": [],
                 "destination": [], "perceived_hazards": [], "avoid_points": [], "current_route": None,
                 "reflection_count": 0, "max_reflections": 2, "is_safe": False, "violations": [], "waypoints": [],
                 "logs": [], "should_retry": False, "detours": {}, "history": [], "best_attempt": None,
                 "perception_source": "none", "strict_perception": True, "detour_strategy": "ring"}
        perception.traffic_perception_agent(state)
        extraction = captured.get("extraction")
        if extraction is None:
            sys.exit(f"scenario {sc['id']}: not in the cache; stop")
        for h in extraction["hazards"]:
            r = check_hazard(h, sc["news_context"])
            r["scenario_id"] = sc["id"]
            rows.append(r)

    n = len(rows)
    bad_street = [r for r in rows if not r["street_ok"]]
    wards = [r for r in rows if "ward_ok" in r]
    depths = [r for r in rows if "depth_ok" in r]
    times = [r for r in rows if "time_status" in r]
    sc_ids = sorted({r["scenario_id"] for r in rows})
    sc_bad = sorted({r["scenario_id"] for r in bad_street})
    res = {
        "scenarios_with_hazards": len(sc_ids), "hazards": n,
        "street_not_in_text": len(bad_street), "street_not_in_text_ci95": wilson(len(bad_street), n),
        "scenarios_with_street_not_in_text": len(sc_bad), "scenarios_ci95": wilson(len(sc_bad), len(sc_ids)),
        "scenario_ids_street_not_in_text": sc_bad,
        "ward": {"checked": len(wards), "not_in_text": sum(1 for r in wards if not r["ward_ok"])},
        "depth": {"checked": len(depths), "not_matched": sum(1 for r in depths if not r["depth_ok"])},
        "time_window": {"with_value": len(times),
                        "ok": sum(1 for r in times if r["time_status"] == "ok"),
                        "fail": sum(1 for r in times if r["time_status"] == "fail"),
                        "unchecked_no_digit": sum(1 for r in times if r["time_status"] == "unchecked")},
        "rows": rows,
    }
    print(f"{n} cached hazards over {len(sc_ids)} scenarios (cache = proposed system only)")
    print(f"  street not in text: {res['street_not_in_text']}/{n}, 95% CI {res['street_not_in_text_ci95']}; "
          f"scenarios {len(sc_bad)}/{len(sc_ids)}, CI {res['scenarios_ci95']}")
    print(f"  ward not in text: {res['ward']['not_in_text']}/{res['ward']['checked']}")
    print(f"  depth not matched: {res['depth']['not_matched']}/{res['depth']['checked']}")
    print(f"  time_window: {res['time_window']}")
    for r in rows:
        flags = [k for k in ("street_ok", "ward_ok", "depth_ok") if r.get(k) is False] + \
                (["time_fail"] if r.get("time_status") == "fail" else [])
        if flags:
            print(f"    scenario {r['scenario_id']}: {r['street']} -> {flags} "
                  f"{ {k: r[k] for k in ('ward', 'depth_cm', 'time_window') if k in r} }")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
        print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
