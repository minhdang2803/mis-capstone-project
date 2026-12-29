"""The cache analysis runs end to end when the Perception cache is present (it is untracked, so skip otherwise)."""
import os
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_HERE = os.path.join(ROOT, ".perception_cache_rq2")                      # main checkout
_WORKTREE = os.path.join(ROOT, "..", "..", ".perception_cache_rq2")      # .worktrees/<name>/ next to the main checkout
CACHE = os.environ.get("PERCEPTION_CACHE_DIR_FOR_TESTS") or (_HERE if os.path.isdir(_HERE) else _WORKTREE)


@pytest.mark.skipif(not os.path.isdir(CACHE), reason="needs the untracked .perception_cache_rq2")
def test_cache_analysis_counts_hazards_without_network():
    proc = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "analyze_cached_extractions.py"),
                           "--cache-dir", CACHE], capture_output=True, text=True, cwd=ROOT)
    assert proc.returncode == 0, proc.stderr
    assert "cached hazards over 42 scenarios" in proc.stdout and "with a depth:" in proc.stdout
