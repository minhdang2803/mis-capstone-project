"""
Build demo.html: a self-contained map page for the committee demo (28/12/2026).

For each of the 42 scenarios it draws the flood zones, the plain OSRM route (B1) and the routes the
Reasoning -> Reflector loop produces with Reflector v2 (ring search) and, for comparison, v1 (one
perpendicular waypoint). Perception is bypassed: the labelled flood zones are passed in as avoid_points
(the same oracle set-up as scripts/routing_ceiling.py), so no Gemini call is made.
The benchmark outcome of the full system (data/results_rq1_v2_reflector2.csv, read only) is shown beside it.

Usage (OSRM must be running: docker compose up -d osrm):
  .venv/bin/python docs/hoidong/demo/build_demo.py
"""
import csv, json, os, sys

os.environ["OSRM_CACHE_ENABLED"] = "0"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)

from app.agents.reasoning import route_reasoning_agent
from app.agents.reflector import reflector_agent
from app.core.settings import settings
from app.services.evaluation import evaluate_route
from app.services.osrm_service import calculate_route_osrm

HERE = os.path.dirname(os.path.abspath(__file__))


def run_loop(sc, strategy="ring"):
    state = {
        "scenario_id": sc["id"], "user_query": sc["user_query"], "news_context": sc["news_context"],
        "origin": [sc["origin"]["lat"], sc["origin"]["lon"]],
        "destination": [sc["destination"]["lat"], sc["destination"]["lon"]],
        "perceived_hazards": [], "avoid_points": [dict(h) for h in sc["ground_truth_hazards"]],
        "current_route": None, "reflection_count": 0, "max_reflections": settings.DEFAULT_MAX_REFLECTIONS,
        "is_safe": False, "violations": [], "waypoints": [], "logs": [], "should_retry": False,
        "detours": {}, "history": [], "best_attempt": None, "perception_source": "oracle",
        "strict_perception": False, "detour_strategy": strategy,
    }
    while True:
        state = route_reasoning_agent(state)
        state = reflector_agent(state)
        if not state["should_retry"]:
            return state


def main():
    scenarios = json.load(open(os.path.join(ROOT, "data/scenarios_v2.json"), encoding="utf-8"))
    bench = {}
    with open(os.path.join(ROOT, "data/results_rq1_v2_reflector2.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            bench.setdefault(int(r["scenario_id"]), {})[r["system"]] = r
    out = []
    for sc in scenarios:
        o = [sc["origin"]["lat"], sc["origin"]["lon"]]; d = [sc["destination"]["lat"], sc["destination"]["lon"]]
        base = calculate_route_osrm(o, d)
        bv = evaluate_route(base["coordinates"], sc["ground_truth_hazards"])
        st = run_loop(sc)
        pv = evaluate_route(st["current_route"]["coordinates"], sc["ground_truth_hazards"])
        st1 = run_loop(sc, "perpendicular")  # Reflector v1, same hazards and budget, for the v1/v2 view
        v1 = evaluate_route(st1["current_route"]["coordinates"], sc["ground_truth_hazards"])
        b = bench.get(sc["id"], {})
        out.append({
            "id": sc["id"], "title": sc["title"], "query": sc["user_query"], "news": sc["news_context"],
            "url": sc.get("source_url"), "origin": sc["origin"], "destination": sc["destination"],
            "hazards": sc["ground_truth_hazards"],
            "base": {"coords": base["coordinates"], "km": round(base["distance_m"] / 1000, 2),
                     "safe": bv["is_safe"], "margin": bv["min_margin_m"]},
            "prop": {"coords": st["current_route"]["coordinates"], "km": round(st["current_route"]["distance_m"] / 1000, 2),
                     "safe": pv["is_safe"], "margin": pv["min_margin_m"], "reflections": st["reflection_count"],
                     "waypoints": st.get("waypoints") or []},
            "v1": {"coords": st1["current_route"]["coordinates"], "km": round(st1["current_route"]["distance_m"] / 1000, 2),
                   "safe": v1["is_safe"], "margin": v1["min_margin_m"], "reflections": st1["reflection_count"],
                   "waypoints": st1.get("waypoints") or [],
                   # every detour attempt v1 made (history[0] is the plain route), to show how it searched
                   "tries": [{"coords": a["route"]["coordinates"], "waypoints": a["waypoints"],
                              "safe": not a["violations"]} for a in st1["history"][1:]]},
            "bench": {k: b[k]["judge_safe"] == "True" for k in ("B1_OSRM", "B2_SINGLE_AGENT", "B1PLUS_ABLATION", "PROPOSED") if k in b},
        })
        print(f"#{sc['id']:>2} OSRM {'safe' if bv['is_safe'] else 'NGẬP'} -> v1 {'safe' if v1['is_safe'] else 'NGẬP'}"
              f" | v2 {'safe' if pv['is_safe'] else 'NGẬP'}")
    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    vend = lambda n: open(os.path.join(HERE, "vendor", n), encoding="utf-8").read()
    html = (tpl.replace("/*LEAFLET_CSS*/", vend("leaflet.css")).replace("/*LEAFLET_JS*/", vend("leaflet.js"))
            .replace("/*DATA*/null", json.dumps(out, ensure_ascii=False)))
    open(os.path.join(HERE, "demo.html"), "w", encoding="utf-8").write(html)
    print("Wrote", os.path.join(HERE, "demo.html"))


if __name__ == "__main__":
    main()
