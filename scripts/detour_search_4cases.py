"""
Independent detour search for the four routing failures (#1, #8, #16, #42), plus a map to look at.

The system's own sweep (Reflector, 64 via points up to 1 km) found no route that keeps out of the
ground-truth flood circles. This script asks a wider question with OSRM only, no LLM and no app code:
is there ANY one-via route, with via points on rings up to --max-km around the midpoint, that stays out
of every circle? It also tries OSRM's own alternatives.

It is an oracle check (ground-truth circles, Perception skipped). "No route found" still only means
"none found by this search": one via point, a driving profile, the circle model.

Usage:
  .venv/bin/python scripts/detour_search_4cases.py --out data/detour_search_4cases_20261221.json \
      --map docs/hoidong/gop_y_02_du_lieu_loi/BAN_DO_4_CA.html
"""
import argparse
import json
import math
import os
import sys
import urllib.error
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OSRM = os.environ.get("OSRM_URL", "http://localhost:5001")
CASES = (1, 8, 16, 42)


def hav_m(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))


def offset(lat, lon, dist_m, bearing_deg):
    b = math.radians(bearing_deg)
    dlat = dist_m * math.cos(b) / 111320.0
    dlon = dist_m * math.sin(b) / (111320.0 * math.cos(math.radians(lat)))
    return lat + dlat, lon + dlon


def osrm(points, alternatives=False):
    coords = ";".join(f"{lon},{lat}" for lat, lon in points)
    url = f"{OSRM}/route/v1/driving/{coords}?overview=full&geometries=geojson"
    if alternatives:
        url += "&alternatives=3"
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            data = json.load(r)
    except urllib.error.HTTPError:           # e.g. a via point with no road near it (NoSegment)
        return []
    if data.get("code") != "Ok":
        return []
    return [{"km": rt["distance"] / 1000, "line": [(c[1], c[0]) for c in rt["geometry"]["coordinates"]]}
            for rt in data["routes"]]


def margin(line, hazards):
    """Smallest (distance to centre - radius) over the route, densified to about 10 m steps. Negative = inside."""
    best = float("inf")
    for a, b in zip(line, line[1:]):
        steps = max(1, int(hav_m(a, b) / 10))
        for i in range(steps + 1):
            p = (a[0] + (b[0] - a[0]) * i / steps, a[1] + (b[1] - a[1]) * i / steps)
            for h in hazards:
                best = min(best, hav_m(p, (h["lat"], h["lon"])) - h["radius_m"])
    return best


def search(s, max_km, ring_step_m, bearings):
    o = (s["origin"]["lat"], s["origin"]["lon"])
    d = (s["destination"]["lat"], s["destination"]["lon"])
    hz = s["ground_truth_hazards"]
    ends_inside = [n for n, p in (("origin", o), ("destination", d))
                   if any(hav_m(p, (h["lat"], h["lon"])) < h["radius_m"] for h in hz)]
    direct = osrm([o, d], alternatives=True)
    base_km = direct[0]["km"] if direct else None
    tried, best = [], None
    for i, rt in enumerate(direct):
        m = margin(rt["line"], hz)
        tried.append({"kind": "osrm_direct" if i == 0 else f"osrm_alt{i}", "km": round(rt["km"], 3), "margin_m": round(m, 1)})
        if best is None or m > best[0]:
            best = (m, rt, tried[-1]["kind"], None)
    mid = ((o[0] + d[0]) / 2, (o[1] + d[1]) / 2)
    n_via = 0
    r = ring_step_m
    while r <= max_km * 1000 + 1:
        for k in range(bearings):
            via = offset(mid[0], mid[1], r, 360.0 * k / bearings)
            n_via += 1
            for rt in osrm([o, via, d]):
                m = margin(rt["line"], hz)
                if m > best[0]:
                    best = (m, rt, "via", via)
        r += ring_step_m
    m, rt, kind, via = best
    return {
        "id": s["id"], "title": s.get("title"), "ends_inside_circle": ends_inside,
        "osrm": tried, "via_points_tried": n_via,
        "best": {"kind": kind, "margin_m": round(m, 1), "km": round(rt["km"], 3),
                 "extra_km": round(rt["km"] - base_km, 3) if base_km else None,
                 "via": [round(via[0], 5), round(via[1], 5)] if via else None},
        "avoidable_found": m >= 0,
        "_map": {"o": o, "d": d, "hz": hz, "direct": direct[0]["line"] if direct else [], "best": rt["line"]},
    }


def write_map(results, path):
    data = json.dumps([{"id": r["id"], "title": r["title"], **r["_map"], "best_margin": r["best"]["margin_m"],
                        "found": r["avoidable_found"]} for r in results], ensure_ascii=False)
    html = """<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><title>Bản đồ 4 ca định tuyến</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>body{margin:0;font-family:-apple-system,Arial,sans-serif}.grid{display:grid;grid-template-columns:1fr 1fr;gap:6px;padding:6px}
.c h3{margin:4px 0;font-size:14px}.c p{margin:0 0 4px;font-size:12px}.m{height:420px;border:1px solid #999}</style>
<p style="padding:6px;margin:0;font-size:13px">Đen: đường ngắn nhất OSRM. Xanh: đường tốt nhất tìm được (lề lớn nhất so với vòng ngập).
Đỏ: vùng ngập chuẩn. Lề âm = vẫn đi vào vùng ngập. Đây là kiểm tra oracle (vùng chuẩn, bỏ qua Perception).</p>
<div class="grid" id="g"></div><script>
const D=__DATA__;
for(const c of D){const el=document.createElement('div');el.className='c';
el.innerHTML=`<h3>Ca #${c.id}: ${c.title||''}</h3><p>Đường tốt nhất: lề ${c.best_margin} m (${c.found?'né được':'không né được'})</p><div class="m" id="m${c.id}"></div>`;
document.getElementById('g').appendChild(el);
const m=L.map('m'+c.id).setView(c.o,14);L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'© OpenStreetMap'}).addTo(m);
const ls=[L.marker(c.o),L.marker(c.d)];for(const h of c.hz){ls.push(L.circle([h.lat,h.lon],{radius:h.radius_m,color:'red'}).bindTooltip(h.street||'').addTo(m));}
if(c.direct.length)ls.push(L.polyline(c.direct,{color:'black',weight:4,opacity:.7}).addTo(m));
ls.push(L.polyline(c.best,{color:'#1565c0',weight:4,dashArray:'6 6'}).addTo(m));
L.marker(c.o).bindTooltip('Đi').addTo(m);L.marker(c.d).bindTooltip('Đến').addTo(m);
const pts=[c.o,c.d,...c.direct,...c.best];for(const h of c.hz){pts.push([h.lat,h.lon]);}
m.fitBounds(L.latLngBounds(pts).pad(0.15));}
</script></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(html.replace("__DATA__", data))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--map")
    ap.add_argument("--max-km", type=float, default=3.0)
    ap.add_argument("--ring-step-m", type=float, default=250)
    ap.add_argument("--bearings", type=int, default=24)
    args = ap.parse_args()
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")
    with open(os.path.join(ROOT, "data", "scenarios_v2.json"), encoding="utf-8") as f:
        sc = json.load(f)
    sc = sc if isinstance(sc, list) else sc["scenarios"]
    results = [search(s, args.max_km, args.ring_step_m, args.bearings) for s in sc if s["id"] in CASES]
    for r in results:
        print(f"#{r['id']}: ends inside {r['ends_inside_circle'] or 'none'}; OSRM {r['osrm']}; "
              f"{r['via_points_tried']} via points; best {r['best']}; avoidable found: {r['avoidable_found']}")
    out = {"osrm": OSRM, "max_km": args.max_km, "ring_step_m": args.ring_step_m, "bearings": args.bearings,
           "results": [{k: v for k, v in r.items() if k != "_map"} for r in results]}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    if args.map:
        write_map(results, args.map)


if __name__ == "__main__":
    main()
