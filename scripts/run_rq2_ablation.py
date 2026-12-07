"""
RQ2 driver: runs PROPOSED with a reflection budget of 0, 1, 2 and 3 on one scenario set.

Order, so that every budget sees the same warm Perception cache:
  1. cold pass at budget 2 on an EMPTY cache  -> {prefix}_cold_k2.csv   (the only pass that calls Gemini
     for extraction; it also measures latency without the cache)
  2. warm passes at budgets 0, 1, 2, 3        -> {prefix}_k{k}.csv      (all cache hits)
  3. scripts/analyze_rq2.py on the four warm files

Gemini cost: one extraction per scenario (42) plus one preflight ping per pass (5) = 47 requests.
Nothing runs unless --yes is given; without it the plan and the cost are printed. Refuses to overwrite
any existing result file or to reuse a non-empty cache directory (unless --reuse-cache).

Usage:
  docker compose up -d osrm
  .venv/bin/python scripts/run_rq2_ablation.py --scenarios data/scenarios_v2.json --yes
"""
import argparse
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LEVELS = (0, 1, 2, 3)


def benchmark(scenarios, budget, out, cache_dir):
    env = {**os.environ, "PERCEPTION_CACHE_ENABLED": "true", "PERCEPTION_CACHE_DIR": cache_dir}
    cmd = [sys.executable, os.path.join(ROOT, "tests", "run_rq1_experiment.py"), "--scenarios", scenarios,
           "--systems", "B1_OSRM,PROPOSED", "--max-reflections", str(budget), "--out", out]
    print("\n$", " ".join(cmd), flush=True)
    if subprocess.run(cmd, env=env, cwd=ROOT).returncode != 0:
        sys.exit(f"benchmark failed at budget {budget}; stop here, do not report partial numbers")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scenarios", default=os.path.join(ROOT, "data", "scenarios_v2.json"))
    ap.add_argument("--prefix", default=os.path.join(ROOT, "data", "results_rq2"))
    ap.add_argument("--cache-dir", default=os.path.join(ROOT, ".perception_cache_rq2"))
    ap.add_argument("--reuse-cache", action="store_true", help="skip the cold pass and use an existing cache")
    ap.add_argument("--yes", action="store_true", help="really run (calls Gemini); without it only the plan is printed")
    args = ap.parse_args()

    import json
    n = len(json.load(open(args.scenarios, encoding="utf-8")))
    cold = f"{args.prefix}_cold_k2.csv"
    plan = ([] if args.reuse_cache else [("cold", 2, cold)]) + [("warm", k, f"{args.prefix}_k{k}.csv") for k in LEVELS]
    gemini = (0 if args.reuse_cache else n) + len(plan)
    print(f"{n} scenarios, {len(plan)} passes, about {gemini} Gemini requests "
          f"({0 if args.reuse_cache else n} extractions + {len(plan)} preflight pings)")
    for kind, k, out in plan:
        print(f"  {kind:<5} budget {k} -> {out}")
    existing = [o for _, _, o in plan if os.path.exists(o)]
    if existing:
        sys.exit(f"refusing to overwrite: {existing}")
    if not args.reuse_cache and os.path.isdir(args.cache_dir) and os.listdir(args.cache_dir):
        sys.exit(f"{args.cache_dir} is not empty; the cold pass needs an empty cache (or use --reuse-cache)")
    if not args.yes:
        print("\nDry run. Add --yes to run.")
        return

    for _, k, out in plan:
        benchmark(args.scenarios, k, out, args.cache_dir)
    entries = len([f for f in os.listdir(args.cache_dir) if f.endswith(".json")]) if os.path.isdir(args.cache_dir) else 0
    print(f"\nPerception cache: {entries} entries for {n} scenarios")
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "analyze_rq2.py"), "--prefix", args.prefix], cwd=ROOT)


if __name__ == "__main__":
    main()
