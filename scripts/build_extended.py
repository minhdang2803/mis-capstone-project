"""
Builds the extended scenario set (docs/thi_nghiem/TIEU_CHI_KICH_BAN_MO_RONG.md) from harvested articles.

  candidates: pick excerpt sentences and geocode their streets -> .cache/candidates.json (for human screening)
  build:      apply data/ext_screening.json (rejections and street fixes), build trips, write --out

Never calls Gemini and never runs any system under test; plain OSRM is used only to construct trips.
"""
import argparse
import datetime as dt
import itertools
import json
import os
import random
import re
import sys
import unicodedata
from collections import Counter

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.dirname(__file__))

import build_heldout as heldout
import build_scenarios_from_news as news_builder
from app.core.geometry import haversine_distance
from app.ingestion import news_collector as nc
from app.services.evaluation import normalize_name
from app.services.geocoding_service import geocode_street

ROOT = news_builder.ROOT
GEO_CACHE = os.path.join(ROOT, ".cache", "geo.json")
HARD_GAP_M = 500
# sentences about forecasts, projects or habitual flooding do not describe a flood that happened
_NOT_EVENT = re.compile(
    r"\bdu an\b|\bchong ngap\b|\bxoa ngap\b|\bdu bao\b|\bnguy co\b|\bco the\b|\bse\b|\bthuong\b|\bhay bi\b"
    r"|\bcu mua\b|\bmoi khi\b|\bnhieu nam\b|\bgiai quyet\b|\bnang cap\b|\bcai tao\b|\bde xuat\b|\bkien nghi\b"
    r"|\btranh\b|\bkhuyen cao\b|\bnam ngoai\b|\btruoc day\b|\bkham pha them\b|\bchu de\b|\bcu tri\b|\bhdnd\b"
    r"|\bdu kien\b|\bke hoach\b|\bhay ngap\b|\bhet ngap\b|\bmoi lan\b|\bquanh nam\b|\bhang nam\b|\bdanh sach\b"
)
# accents kept on purpose: "Đồng Nai" is a province, "động đến" is not "Đồng Đen"
_OUTSIDE = re.compile(
    r"Cần Thơ|Ninh Kiều|Vĩnh Long|Yên Bái|Lào Cai|Tuy H[òo][àa]?|Phú Yên|Đồng Tháp|Bạc Liêu|Sóc Trăng|Cà Mau|Kiên Giang"
    r"|Phú Quốc|Bình Dương|Thủ Dầu Một|Thuận An|Dĩ An|Đồng Nai|Biên H[òo][àa]?|Vũng Tàu|Bà Rịa|Đà Lạt|Lâm Đồng|Đắk|Đăk"
    r"|Đắc Lắc|Buôn M[aê]|Pleiku|Gia Lai|Kon Tum|Quảng (?:Ngãi|Nam|Trị|Bình|Ninh)|TP\.? Huế|Thừa Thiên|Đà Nẵng|Hội An"
    r"|Nha Trang|Khánh H[òo][àa]?|Hà Nội|Bình Định|Quy Nhơn|Đông Hà|Hải Phòng|Nghệ An|Hà Tĩnh|Thanh H[óo][áa]?|Long An"
    r"|Tiền Giang|Mỹ Tho|Bến Tre|Trà Vinh|Tây Ninh|Bình Phước|Bình Thuận|Phan Thiết|An Giang|Long Xuyên|Hậu Giang"
)
_HCM = re.compile(r"TP\.? ?HCM|Hồ Chí Minh|Sài Gòn|Thủ Đức", re.I)
_PLACE_BEFORE = re.compile(
    r"(?:\bP\.|\bQ\.|\bH\.|\bTP\.?|phường|quận|huyện|xã|thôn|cầu|chợ|khu dân cư|KDC|KCN|khu công nghiệp|bến xe|kênh|rạch"
    r"|ông|bà|anh|chị|tập đoàn|công nghiệp|công ty|trường|bệnh viện|công viên)\s*$", re.I)
_JUNK = {"quận", "tp", "khu", "hẻm", "cầu", "chợ", "này", "đó", "hcm", "sài gòn", "quốc lộ", "thủ đức"}


def day(s):
    return dt.date.fromisoformat(s)


def near_any(d, dates, window=1):
    return any(abs((d - x).days) <= window for x in dates)


def used_event_dates():
    dates = []
    for name in ("scenarios_v2.json", "scenarios_heldout.json", "news_candidates.json"):
        with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
            for row in json.load(f):
                if row.get("event_date"):
                    dates.append(day(row["event_date"][:10]))
    return dates


def clean_streets(streets, text):
    """Drop names that are not streets in this sentence: wrong accents, wards, people, or cut-off names."""
    text = unicodedata.normalize("NFC", text)
    out = []
    for s in streets:
        name = unicodedata.normalize("NFC", s)
        for m in re.finditer(rf"(?<!\w){re.escape(name)}(?!\w)", text, re.I):
            if not (m.group(0)[0].isupper() or m.group(0)[0].isdigit()) or _PLACE_BEFORE.search(text[: m.start()]):
                continue
            nxt = re.match(r"\s+(\w+)", text[m.end():])
            if nxt and nxt.group(1)[0].isupper():  # "Nguyễn Tất" + "Thành": extend instead of guessing
                if nxt.group(1) == "Thành" and name == "Nguyễn Tất":
                    out.append("Nguyễn Tất Thành")
                continue
            out.append(name)
            break
    return list(dict.fromkeys(out))


def explicit_date(text, published):
    """Date written in the sentence ('19.5', '7-5', '14/9/2020'); None when absent."""
    for d, m, y in re.findall(r"(?:ngày|sáng|chiều|tối|trưa|đêm|khuya|hôm|qua|nay)\s+(\d{1,2})[./-](\d{1,2})(?:[./-](\d{4}))?(?!\d|\s*(?:cm|m)\b)", text, re.I):
        try:
            x = dt.date(int(y) if y else published.year, int(m), int(d))
        except ValueError:
            continue
        return x if y or x <= published else x.replace(year=x.year - 1)
    return None


def url_date(url):
    m = re.search(r"-(20\d{2})(\d{2})(\d{2})\d{6,}\.htm", url)
    return "-".join(m.groups()) if m else None


class Geo:
    def __init__(self):
        self.cache = json.load(open(GEO_CACHE, encoding="utf-8")) if os.path.exists(GEO_CACHE) else {}

    def __call__(self, street):
        key = normalize_name(street)
        if key not in self.cache:
            g = geocode_street(street)
            trusted = g and (
                (g["geocode_source"] == "gazetteer" and normalize_name(g["street"]) == key)
                or g["geocode_source"] == "nominatim+photon"
            )
            self.cache[key] = (
                {k: g[k] for k in ("lat", "lon", "radius_m", "geocode_source")} | {"street": street} if trusted else None
            )
            with open(GEO_CACHE, "w", encoding="utf-8") as f:
                json.dump(self.cache, f, ensure_ascii=False)
        return self.cache[key]


def zones_of(streets, geo):
    out = []
    for s in streets:
        if normalize_name(s) in _JUNK or len(s) < 3:
            continue
        z = geo(s)
        if z and all(haversine_distance(z["lat"], z["lon"], o["lat"], o["lon"]) > 1 for o in out):
            out.append({**z, "street": s})
    return out


def is_hard(zones):
    return any(
        haversine_distance(a["lat"], a["lon"], b["lat"], b["lon"]) - a["radius_m"] - b["radius_m"] <= HARD_GAP_M
        for a, b in itertools.combinations(zones, 2)
    )


def candidates(args):
    used = used_event_dates()
    geo = Geo()
    events = []  # [date, [candidate]]
    rows = [json.loads(line) for line in open(args.articles, encoding="utf-8")]
    seen_sentences = set()
    pool = []
    why = Counter()
    for a in rows:
        a["published"] = a["published"] or url_date(a["url"])
        if not a["flood"] or not a["published"] or a["published"] < "2017":
            continue
        pub = day(a["published"])
        title_outside = _OUTSIDE.search(a["title"]) and not _HCM.search(a["title"])
        for f in a["flood"]:
            s = f["s"]
            key = normalize_name(s)
            if key in seen_sentences:
                continue
            seen_sentences.add(key)
            text = re.sub(r"giáp (?:với )?(?:tỉnh )?Bình Dương", "", unicodedata.normalize("NFC", s))
            event = explicit_date(s, pub) or pub
            streets = clean_streets(f["streets"], s)
            reason = (
                "length" if not 40 <= len(s) <= 600 else
                "not an event that happened" if _NOT_EVENT.search(nc.fold(s)) else
                "outside HCMC" if _OUTSIDE.search(text) or (title_outside and not _HCM.search(text)) else
                "event more than 7 days before the article" if not 0 <= (pub - event).days <= 7 else
                "event already used in an earlier set" if near_any(event, used) else
                "no real street name" if not streets else None
            )
            why[reason or "kept"] += 1
            if not reason:
                pool.append(({**a, "event": event}, {"s": s, "streets": streets}))
    print(why.most_common())
    print(f"{len(pool)} sentences to geocode", flush=True)
    for i, (a, f) in enumerate(sorted(pool, key=lambda p: (p[0]["event"], p[0]["url"]))):
        z = zones_of(f["streets"], geo)
        if i % 100 == 0:
            print(f"  geocoded {i}", flush=True)
        if not z:
            continue
        cand = {"date": a["published"], "url": a["url"], "outlet": a["outlet"], "title": a["title"],
                "excerpt": f["s"], "zones": z, "hard": is_hard(z)}
        d = a["event"]
        for ev in events:
            if abs((d - ev["date"]).days) <= 1:
                ev["items"].append(cand)
                break
        else:
            events.append({"date": d, "items": [cand]})
    out = []
    for ev in events:
        ranked = sorted(ev["items"], key=lambda c: (c["hard"], len(c["zones"])), reverse=True)
        chosen, taken = [], set()
        for c in ranked:  # up to 4 per event go to screening; the build keeps at most 2
            names = {normalize_name(z["street"]) for z in c["zones"]}
            if names & taken:
                continue
            taken |= names
            chosen.append(c)
            if len(chosen) == args.per_event:
                break
        for c in chosen:
            c["event_date"] = ev["date"].isoformat()
        out += chosen
    for i, c in enumerate(out):
        c["cid"] = f"E{i + 1:03d}"
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"{len(out)} candidates from {len(events)} events, {sum(c['hard'] for c in out)} hard -> {args.out}")


def build(args):
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")
    cands = json.load(open(args.candidates, encoding="utf-8"))
    screen = json.load(open(args.screening, encoding="utf-8"))
    geo = Geo()
    ref = [os.path.join(ROOT, "data", n) for n in ("scenarios_v2.json", "scenarios_heldout.json")]
    old_streets = set().union(*(heldout.used_streets(p) for p in ref))
    old_zones = [z for p in ref for z in heldout.used_zones(p)]
    used = used_event_dates()
    dropped, ready = [], []
    for c in cands:
        def drop(reason):
            dropped.append((c["cid"], c["url"], reason))
        if c["cid"] in screen["reject"]:
            drop(screen["reject"][c["cid"]])
            continue
        event = explicit_date(c["excerpt"], day(c["date"])) or day(c["date"])
        if not 0 <= (day(c["date"]) - event).days <= 7 or near_any(event, used):
            drop("trận ngập đã dùng ở bộ cũ hoặc quá 7 ngày trước bài báo")
            continue
        zones = zones_of(screen["streets"].get(c["cid"], [z["street"] for z in c["zones"]]), geo)
        if not zones:
            drop("không định vị được đường nào")
            continue
        ready.append({**c, "zones": zones, "hard": is_hard(zones), "event_date": event.isoformat()})
    ready.sort(key=lambda c: (c["event_date"], c["cid"]))
    anchor, group = None, 0
    for c in ready:  # days next to each other count as one flood event
        if anchor is None or (day(c["event_date"]) - anchor).days > 1:
            anchor, group = day(c["event_date"]), group + 1
        c["event_group"] = group
    picked, use, per_event, pairs, pool = [], Counter(), {}, set(), list(ready)

    def names(c):
        return {normalize_name(z["street"]) for z in c["zones"]}

    # Order uses only geometry and street names: 60 hard cases first, then whatever repeats streets least.
    while pool and len(picked) < args.target:
        want_hard = sum(c["hard"] for c in picked) < args.min_hard and any(c["hard"] for c in pool)
        c = min((c for c in pool if c["hard"] or not want_hard), key=lambda c: (
            len(per_event.get(c["event_group"], [])), sum(use[n] for n in names(c)) / len(c["zones"]), c["cid"]))
        pool.remove(c)
        same = per_event.setdefault(c["event_group"], [])
        if len(same) >= 2 or any(names(c) & names(o) for o in same):
            dropped.append((c["cid"], c["url"], "trận này đã có 2 ca, hoặc trùng vùng ngập với ca kia"))
            continue
        gt = [{k: z[k] for k in ("street", "lat", "lon", "radius_m")} for z in c["zones"]]
        trip = news_builder.find_trip(gt, random.Random(f"ext-{c['url']}-{c['cid']}"))
        if trip is None or (tuple(trip[0]), tuple(trip[1])) in pairs:
            dropped.append((c["cid"], c["url"], "không dựng được chuyến đi cắt vùng ngập với hai đầu nằm ngoài vùng"))
            continue
        o, d, _ = trip
        pairs.add((tuple(o), tuple(d)))
        same.append(c)
        use.update(names(c))
        picked.append(c)
        c["scenario"] = {
            "title": f"{c['title']} ({day(c['date']):%d/%m/%Y})",
            "user_query": f"Chỉ đường đi qua khu vực {gt[0]['street']} và né các điểm ngập",
            "news_context": c["excerpt"], "source_type": "news", "source_url": c["url"],
            "source_outlet": c["outlet"], "published_date": f"{day(c['date']):%d/%m/%Y}",
            "event_date": c["event_date"], "event_group": c["event_group"], "news_candidate_id": c["cid"],
            "excerpt_verified": False, "review_status": "chờ sếp duyệt",
            "batch": 1 if len(picked) <= args.first_batch else 2, "hard": c["hard"],
            "new_street": not any(heldout.overlaps(z["street"], old_streets) for z in gt),
            "new_zone": not any(heldout.touches(z, old_zones, 0) for z in gt),
            "origin": {"name": f"Điểm đi gần {gt[0]['street']}", "lat": o[0], "lon": o[1]},
            "destination": {"name": f"Điểm đến sau {gt[0]['street']}", "lat": d[0], "lon": d[1]},
            "ground_truth_hazards": gt,
        }
    out = [{"id": i, **c["scenario"]} for i, c in enumerate(picked, 1)]
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open(args.dropped, "w", encoding="utf-8") as f:
        json.dump([dict(zip(("cid", "url", "reason"), r)) for r in dropped], f, ensure_ascii=False, indent=1)
    for b in (1, 2):
        s = [x for x in out if x["batch"] == b]
        print(f"batch {b}: {len(s)} cases, hard {sum(x['hard'] for x in s)}, new_street {sum(x['new_street'] for x in s)}, "
              f"new_zone {sum(x['new_zone'] for x in s)}, events {len({x['event_group'] for x in s})}")
    print(f"ready {len(ready)}, dropped {len(dropped)}", Counter(r[2] for r in dropped).most_common())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["candidates", "build"])
    ap.add_argument("--articles", default=os.path.join(ROOT, ".cache", "articles.jsonl"))
    ap.add_argument("--candidates", default=os.path.join(ROOT, "data", "ext_candidates.json"))
    ap.add_argument("--screening", default=os.path.join(ROOT, "data", "ext_screening.json"))
    ap.add_argument("--dropped", default=os.path.join(ROOT, "data", "ext_dropped.json"))
    ap.add_argument("--per-event", type=int, default=3)
    ap.add_argument("--target", type=int, default=1000)
    ap.add_argument("--first-batch", type=int, default=130)
    ap.add_argument("--min-hard", type=int, default=60)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    {"candidates": candidates, "build": build}[args.step](args)


if __name__ == "__main__":
    main()
