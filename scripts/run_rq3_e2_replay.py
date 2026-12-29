"""
RQ3 experiment E2: replay of the 42 dated news articles (docs/thi_nghiem/RQ3_KB_DESIGN.md, section 5).

The articles are sorted by posting date; each one is a query at that moment, and its input text is the `excerpt`.
For every query the script builds the set of avoid zones that each condition would hold and measures it. There is no
routing and no detour length: the articles have no origin/destination pair, so E2 stays at the level of zone sets.

  C0/C1            zones extracted from the article itself (C0 and C1 differ in cost only, not in the zones)
  C2 (TTL 6/12/72) the article's own zones plus every zone of EARLIER approved articles whose entry has not expired
  C2-no-expiry     as C2 but entries never expire
  gazetteer        all 118 static points of data/hcmc_flood_blackspots.json, always on

Measures per condition over the 42 queries:
  stale   zones in the set that come from another event (other event_group) and whose street the article does not
          name at all. Reported: queries with >= 1 stale zone, mean stale zones per query.
  missed  streets of the article that the set does not contain. Main figure: streets listed for the article that
          its excerpt actually names (the model only reads the excerpt); secondary: every listed street.
  hits    C2 only: queries where the KB lookup would answer without Gemini, versus queries that still need Gemini.

Gemini (AGENTS.md rule 1): the default mode is a dry run (there is no --dry-run flag; --execute turns it off), which makes no network call and prints the exact number of
Gemini calls a real run needs (articles whose extraction is not in the cache). A real run needs --execute, refuses
to start if the need exceeds --max-calls (default 45), counts every call before it is made, and stops at the cap.
There are no retries (retries=0, client max_retries=0): a failed article stops the run, and the cache keeps the
finished ones, so a re-run costs nothing for them.

Usage:
  .venv/bin/python scripts/run_rq3_e2_replay.py --out data/results_rq3_e2_20261215.json            # dry run
  PERCEPTION_CACHE_DIR=... .venv/bin/python scripts/run_rq3_e2_replay.py --out ... --execute        # real run
Never overwrites an existing --out file.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from app.core.settings import settings  # noqa: E402
from app.services import knowledge_base as kb  # noqa: E402

TZ = timezone(timedelta(hours=7))  # articles carry a date only; a post is taken to be at 00:00 Vietnam time
TTL_LEVELS_H = (6, 12, 72)
NO_EXPIRY = "9999-12-31T00:00:00+00:00"
WINDOWS_H = (6, 12, 24, 72)
REVIEWER = "experiment-seed"  # an experiment shortcut for the human review step, not a real review
CAP_DEFAULT = 45


# --- data ------------------------------------------------------------------------------------

def parse_posted(text: str) -> datetime:
    d, m, y = (int(x) for x in text.split("/"))
    return datetime(y, m, d, tzinfo=TZ)


def load_articles(path: str) -> List[Dict[str, Any]]:
    """Articles sorted by posting time, ties by id; each gets a `t` (datetime)."""
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    arts = [dict(a, t=parse_posted(a["published_date"])) for a in raw]
    arts.sort(key=lambda a: (a["t"], a["id"]))
    return arts


def load_gazetteer(path: Optional[str] = None) -> List[Dict[str, Any]]:
    path = path or os.path.join(ROOT, "data", "hcmc_flood_blackspots.json")
    with open(path, encoding="utf-8") as f:
        pts = json.load(f)["blackspots"]
    return [{"street": p["street"], "lat": p["lat"], "lon": p["lon"],
             "radius_m": p.get("radius_m", settings.DEFAULT_HAZARD_RADIUS_M)} for p in pts]


def named_in(street: str, text: str) -> bool:
    """The street name appears in the text verbatim (accent- and case-insensitive)."""
    return bool(re.search(rf"(?<!\w){re.escape(kb.fold_key(street))}(?!\w)", kb.fold_key(text)))


def window_pairs(arts: List[Dict[str, Any]]) -> Dict[str, Dict[str, int]]:
    """Pairs (earlier, later) closer in time than each window, split by whether they share an event_group.
    A pair inside a window is the only way an entry of the earlier article is still live for the later one."""
    out = {}
    for h in WINDOWS_H:
        total = same = 0
        for i, a in enumerate(arts):
            for b in arts[i + 1:]:
                if b["t"] - a["t"] < timedelta(hours=h):
                    total += 1
                    same += a["event_group"] == b["event_group"]
        out[f"{h}h"] = {"pairs": total, "same_event_group": same, "different_event_group": total - same}
    return out


# --- zone sets and measures ------------------------------------------------------------------

def _zone(h: Dict[str, Any], origin: str, event: Optional[str]) -> Dict[str, Any]:
    return {"street": h["street"], "lat": h["lat"], "lon": h["lon"], "radius_m": h.get("radius_m"),
            "origin": origin, "event_group": event}


def _article_keys(art: Dict[str, Any], own: List[Dict[str, Any]]) -> Dict[str, Set[str]]:
    listed = {kb.fold_key(s) for s in art.get("streets") or []}
    extracted = {kb.fold_key(h["street"]) for h in own}
    named = {kb.fold_key(s) for s in art.get("streets") or [] if named_in(s, art["excerpt"])}
    return {"belongs": listed | extracted, "named": named, "listed": listed}


def measure(art: Dict[str, Any], own: List[Dict[str, Any]], zones: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Stale zones and missed streets of one zone set for one article."""
    keys = _article_keys(art, own)
    present = {kb.fold_key(z["street"]) for z in zones}
    stale = [z for z in zones if z["event_group"] != art["event_group"] and kb.fold_key(z["street"]) not in keys["belongs"]]
    return {
        "n_zones": len(zones),
        "stale": [{"street": z["street"], "origin": z["origin"], "event_group": z["event_group"]} for z in stale],
        "n_stale": len(stale),
        "missed_named": sorted(keys["named"] - present),
        "n_named": len(keys["named"]),
        "missed_listed": sorted(keys["listed"] - present),
        "n_listed": len(keys["listed"]),
    }


def new_kb() -> "kb.KnowledgeBase":
    return kb.KnowledgeBase(os.path.join("/nonexistent", "kb.jsonl"))  # in memory, never saved


def _store(base, art: Dict[str, Any], hazards: List[Dict[str, Any]], expires: Optional[str],
           ttl_h: Optional[float], owner: Dict[str, str]) -> int:
    """Add an article's hazards as approved entries; return how many the ingest checks rejected."""
    rejected = 0
    for h in hazards:
        try:
            e = base.add_pending(h, art["t"].isoformat(), source_url=art.get("url"), outlet=art.get("outlet"),
                                 excerpt=art["excerpt"], source_text=art["excerpt"])
        except kb.KBValidationError:
            rejected += 1
            continue
        e.expires_at = expires if ttl_h is None else (art["t"] + timedelta(hours=ttl_h)).isoformat()
        base.approve(e.id, REVIEWER, 2, art["t"])
        owner[e.id] = art["event_group"]
    return rejected


def _newest_per_street(entries: List[Any]) -> List[Any]:
    """One entry per street (the most recently posted), like KnowledgeBase._live_by_street. Counting every raw entry
    counted a street once for each article that mentioned it (first E2 run: 80 stale zones on 51 distinct streets)."""
    best: Dict[str, Any] = {}
    for e in entries:
        k = kb.fold_key(e.street)
        if k not in best or kb.parse_time(e.posted_at) > kb.parse_time(best[k].posted_at):
            best[k] = e
    return list(best.values())


def run_conditions(arts: List[Dict[str, Any]], extractions: Dict[str, List[Dict[str, Any]]],
                   gazetteer: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Replay in time order. `extractions[id]` are the zones Perception produced for that article."""
    conds = [f"C2_ttl{h}h" for h in TTL_LEVELS_H] + ["C2_no_expiry"]
    bases = {c: new_kb() for c in conds}
    owners: Dict[str, Dict[str, str]] = {c: {} for c in conds}
    rejected = {c: 0 for c in conds}
    gaz_zones = [_zone(g, "gazetteer", None) for g in gazetteer]
    rows = []
    for art in arts:
        own = extractions.get(art["id"], [])
        own_zones = [_zone(h, "own", art["event_group"]) for h in own]
        row = {"id": art["id"], "published_date": art["published_date"], "event_group": art["event_group"],
               "streets": art.get("streets"), "excerpt": art["excerpt"], "extracted": [h["street"] for h in own],
               "conditions": {}}
        row["conditions"]["C0_C1"] = measure(art, own, own_zones)
        for c in conds:
            base = bases[c]
            live = _newest_per_street(base.live_entries(art["t"]))      # as KnowledgeBase.lookup/near do: one entry per street
            own_keys = {kb.fold_key(z["street"]) for z in own_zones}
            kb_zones = [_zone(e.to_hazard(), "kb", owners[c][e.id]) for e in live if kb.fold_key(e.street) not in own_keys]
            m = measure(art, own, own_zones + kb_zones)
            m["n_kb_zones"] = len(kb_zones)
            lookup = base.lookup(kb.extract_query_streets(art["excerpt"]), art["t"])
            m["kb_hit"] = bool(lookup.hit)
            row["conditions"][c] = m
        row["conditions"]["gazetteer_static"] = measure(art, own, gaz_zones)
        for c in conds:  # this article becomes visible to LATER queries only
            ttl = None if c == "C2_no_expiry" else float(c[len("C2_ttl"):-1])
            rejected[c] += _store(bases[c], art, own, NO_EXPIRY if ttl is None else None, ttl, owners[c])
        rows.append(row)
    return {"rows": rows, "kb_rejected_at_ingest": rejected}


def summarise(rows: List[Dict[str, Any]], n_distinct_texts: int) -> Dict[str, Any]:
    names = list(rows[0]["conditions"]) if rows else []
    out = {}
    for c in names:
        ms = [r["conditions"][c] for r in rows]
        n = len(ms)
        s = {
            "queries": n,
            "queries_with_stale": sum(1 for m in ms if m["n_stale"]),
            "mean_stale_per_query": round(sum(m["n_stale"] for m in ms) / n, 3) if n else 0.0,
            "total_stale": sum(m["n_stale"] for m in ms),
            "missed_named": sum(len(m["missed_named"]) for m in ms),
            "named_total": sum(m["n_named"] for m in ms),
            "missed_listed": sum(len(m["missed_listed"]) for m in ms),
            "listed_total": sum(m["n_listed"] for m in ms),
            "mean_zones_per_query": round(sum(m["n_zones"] for m in ms) / n, 2) if n else 0.0,
        }
        if c.startswith("C2"):
            hits = sum(1 for m in ms if m["kb_hit"])
            s["kb_hits"], s["gemini_calls_still_needed"] = hits, n - hits
        out[c] = s
    out["_gemini_calls_without_kb"] = {"C0": len(rows), "C1": n_distinct_texts}
    return out


# --- Perception (the only part that can call Gemini) -----------------------------------------

class GeminiCapReached(BaseException):
    """Raised before a call that would pass the cap. BaseException so no `except Exception` swallows it."""


class _DryRunMiss(BaseException):
    pass


def _state(text: str, aid: str) -> Dict[str, Any]:
    return {"scenario_id": aid, "user_query": "", "news_context": text, "origin": [], "destination": [],
            "perceived_hazards": [], "avoid_points": [], "current_route": None, "reflection_count": 0,
            "max_reflections": 0, "is_safe": False, "violations": [], "waypoints": [], "logs": [],
            "should_retry": False, "detours": {}, "history": [], "best_attempt": None,
            "perception_source": "none", "strict_perception": True, "detour_strategy": "ring"}


class _NoopModel:
    """Stand-in for the Gemini client in a dry run: building it must not need a key or the network."""

    def __init__(self, **kw):
        pass

    def with_structured_output(self, *_a, **_k):
        return self

    def invoke(self, *_a, **_k):  # never reached: invoke_with_retry is replaced too
        raise _DryRunMiss()


def probe_cache(arts: List[Dict[str, Any]], cache_dir: str) -> Dict[str, Dict[str, Any]]:
    """For each article: is its Perception extraction in `cache_dir`? Makes no network call and spends nothing:
    the real agent runs, but its LLM call, client and geocoder are replaced. Also records the cache key."""
    from app.agents import perception as P
    from app.services import perception_cache as pc

    saved = (P.invoke_with_retry, P.ChatGoogleGenerativeAI, P.geocode_street, pc.load,
             settings.PERCEPTION_CACHE_ENABLED, settings.PERCEPTION_CACHE_DIR, settings.GOOGLE_API_KEY, settings.KB_ENABLED)
    real_load, found = pc.load, {}

    def spy_load(model, prompt):
        found["key"] = pc.cache_key(model, prompt)
        r = real_load(model, prompt)
        found["hit"] = r is not None
        return r

    def miss(*_a, **_k):
        found["hit"] = False        # a cache file that is read but unusable still needs a Gemini call
        raise _DryRunMiss()

    try:
        P.invoke_with_retry, P.ChatGoogleGenerativeAI, P.geocode_street, pc.load = miss, _NoopModel, (lambda *a, **k: None), spy_load
        settings.PERCEPTION_CACHE_ENABLED, settings.PERCEPTION_CACHE_DIR = True, cache_dir
        settings.GOOGLE_API_KEY, settings.KB_ENABLED = "dry-run", False
        out = {}
        for a in arts:
            found.clear()
            try:
                P.traffic_perception_agent(_state(a["excerpt"], a["id"]))
            except _DryRunMiss:
                pass
            out[a["id"]] = {"cached": bool(found.get("hit")), "key": found.get("key")}
        return out
    finally:
        (P.invoke_with_retry, P.ChatGoogleGenerativeAI, P.geocode_street, pc.load,
         settings.PERCEPTION_CACHE_ENABLED, settings.PERCEPTION_CACHE_DIR, settings.GOOGLE_API_KEY, settings.KB_ENABLED) = saved


def make_real_perceive(cache_dir: str, max_calls: int, counter: Dict[str, int]) -> Callable[[str, str], List[Dict[str, Any]]]:
    """Perception with the RQ1 configuration (model from settings, temperature 0), the E2 cache, strict mode, no KB.
    Every Gemini call goes through a counter that stops the run at the cap, before the call is made."""
    from app.agents import perception as P

    real_retry, real_chat = P.invoke_with_retry, P.ChatGoogleGenerativeAI

    def counted_retry(fn, *a, **k):
        def one_call(*x, **y):
            if counter["calls"] >= max_calls:
                raise GeminiCapReached(f"cap of {max_calls} Gemini calls reached")
            counter["calls"] += 1
            return fn(*x, **y)
        return real_retry(one_call, *a, retries=0, **k)  # no retry loop: a failure stops the run

    def chat_no_client_retry(**kw):
        kw["max_retries"] = 0  # so the counter equals the number of requests
        return real_chat(**kw)

    P.invoke_with_retry, P.ChatGoogleGenerativeAI = counted_retry, chat_no_client_retry
    settings.PERCEPTION_CACHE_ENABLED, settings.PERCEPTION_CACHE_DIR, settings.KB_ENABLED = True, cache_dir, False

    def perceive(text: str, aid: str) -> List[Dict[str, Any]]:
        out = P.traffic_perception_agent(_state(text, aid))
        return [dict(h) for h in out["avoid_points"]]

    return perceive


# --- main ------------------------------------------------------------------------------------

def _git_head() -> Optional[str]:
    try:
        return subprocess.check_output(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return None


def seed_cache(probe_src: Dict[str, Dict[str, Any]], probe_dst: Dict[str, Dict[str, Any]], src: str, dst: str) -> int:
    """Copy cached extractions that the E2 cache lacks from another cache dir (same key = same model and prompt)."""
    os.makedirs(dst, exist_ok=True)
    n = 0
    for aid, d in probe_dst.items():
        s = probe_src.get(aid)
        if not d["cached"] and s and s["cached"] and s["key"]:
            shutil.copyfile(os.path.join(src, f"{s['key']}.json"), os.path.join(dst, f"{s['key']}.json"))
            n += 1
    return n


def main(argv=None, perceive_factory=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--candidates", default=os.path.join(ROOT, "data", "news_candidates.json"))
    ap.add_argument("--cache-dir", default=os.environ.get("PERCEPTION_CACHE_DIR") or os.path.join(ROOT, ".perception_cache_e2"))
    ap.add_argument("--seed-cache-from", default="", help="optional: copy matching extractions from this cache dir first")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-calls", type=int, default=CAP_DEFAULT)
    ap.add_argument("--execute", action="store_true", help="real run (may call Gemini); without it only a dry run")
    args = ap.parse_args(argv)
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists; choose a new --out")

    arts = load_articles(args.candidates)
    cache_dir = os.path.abspath(args.cache_dir)
    pr = probe_cache(arts, cache_dir)
    seedable = 0
    if args.seed_cache_from:
        src = probe_cache(arts, os.path.abspath(args.seed_cache_from))
        seedable = sum(1 for a in arts if not pr[a["id"]]["cached"] and src[a["id"]]["cached"])
    need = [a["id"] for a in arts if not pr[a["id"]]["cached"]]
    windows = window_pairs(arts)
    print(f"{len(arts)} articles, cache {cache_dir}")
    print(f"  extraction already cached: {len(arts) - len(need)}; Gemini calls a real run needs: {len(need)}"
          + (f" (or {len(need) - seedable} if seeded from {args.seed_cache_from}: {seedable} reusable)" if args.seed_cache_from else ""))
    print("  article pairs closer in time than the TTL (same / different event_group):")
    for k, v in windows.items():
        print(f"    < {k}: {v['pairs']} ({v['same_event_group']} / {v['different_event_group']})")
    if not args.execute:
        print("dry run: no Gemini call, no file written. Pass --execute to run for real.")
        return {"need": need, "windows": windows}

    if args.seed_cache_from and seedable:
        print(f"seeded {seed_cache(src, pr, os.path.abspath(args.seed_cache_from), cache_dir)} cache entries")
        pr = probe_cache(arts, cache_dir)
        need = [a["id"] for a in arts if not pr[a["id"]]["cached"]]
    if len(need) > args.max_calls:
        sys.exit(f"a real run needs {len(need)} Gemini calls, above the cap of {args.max_calls}; nothing was called")
    counter = {"calls": 0}
    perceive = (perceive_factory or make_real_perceive)(cache_dir, args.max_calls, counter)
    extractions: Dict[str, List[Dict[str, Any]]] = {}
    for a in arts:
        extractions[a["id"]] = perceive(a["excerpt"], a["id"])
        print(f"  {a['id']} {a['published_date']}: {len(extractions[a['id']])} zones (Gemini calls so far {counter['calls']})", flush=True)
    res = run_conditions(arts, extractions, load_gazetteer())
    summary = summarise(res["rows"], len({a["excerpt"] for a in arts}))
    doc = {"meta": {"experiment": "RQ3 E2 replay", "created": datetime.now(TZ).isoformat(timespec="seconds"),
                    "git_head": _git_head(), "model": settings.GEMINI_MODEL, "temperature": 0.0,
                    "articles": len(arts), "gemini_calls_used": counter["calls"], "gemini_call_cap": args.max_calls,
                    "ttl_levels_h": list(TTL_LEVELS_H), "posted_at_rule": "date at 00:00 Vietnam time",
                    "cache_dir": os.path.basename(cache_dir), "reviewer": REVIEWER,
                    "kb_rejected_at_ingest": res["kb_rejected_at_ingest"]},
           "windows": windows, "summary": summary, "queries": res["rows"]}
    with open(args.out, "x", encoding="utf-8") as f:  # "x": fails rather than overwrite
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print(f"wrote {args.out}; Gemini calls used: {counter['calls']}")
    return doc


if __name__ == "__main__":
    main()
