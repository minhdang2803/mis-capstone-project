"""
On-disk cache for the Perception agent's raw Gemini extraction (RQ2).

Why: RQ2 varies only the Reflector's reflection budget, so the Perception step is identical across
every level. Caching the LLM answer lets each scenario call Gemini once for all levels, which saves
quota and removes Gemini's latency jitter from the comparison between levels.

What is cached: the structured extraction returned by Gemini, before geocoding. Geocoding, Reasoning
and the Reflector always run live, so the cache never changes what they do.
Key: sha256 of model name + full prompt (the prompt embeds the news text), so changing the model,
the prompt wording or the article is a cache miss, never a stale hit.

Off by default (PERCEPTION_CACHE_ENABLED=false): the frozen RQ1 behaviour is untouched unless it is
switched on. A broken or unreadable cache entry is treated as a miss; the cache can never fail a run.
"""
import hashlib
import json
import os
import tempfile
import time
from typing import Any, Dict, Optional

from app.core.settings import settings

STATS: Dict[str, int] = {"hits": 0, "misses": 0, "stores": 0}


def reset_stats() -> None:
    for k in STATS:
        STATS[k] = 0


def cache_key(model: str, prompt: str) -> str:
    return hashlib.sha256(f"{model}\n{prompt}".encode("utf-8")).hexdigest()


def _path(key: str) -> str:
    return os.path.join(settings.PERCEPTION_CACHE_DIR, f"{key}.json")


def load(model: str, prompt: str) -> Optional[Dict[str, Any]]:
    """Returns the cached extraction payload, or None on a miss or an unreadable entry."""
    key = cache_key(model, prompt)
    try:
        with open(_path(key), encoding="utf-8") as f:
            entry = json.load(f)
        if (not isinstance(entry, dict) or entry.get("key") != key
                or not isinstance(entry.get("extraction"), dict)):
            raise ValueError("malformed cache entry")
    except (OSError, ValueError):
        STATS["misses"] += 1
        return None
    STATS["hits"] += 1
    return entry["extraction"]


def store(model: str, prompt: str, extraction: Dict[str, Any]) -> None:
    """Writes one entry atomically. Failures are swallowed: a cache write must not fail a run."""
    key = cache_key(model, prompt)
    tmp = None
    try:
        os.makedirs(settings.PERCEPTION_CACHE_DIR, exist_ok=True)
        entry = {"key": key, "model": model, "created_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                 "extraction": extraction}
        fd, tmp = tempfile.mkstemp(dir=settings.PERCEPTION_CACHE_DIR, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(entry, f, ensure_ascii=False)
        os.replace(tmp, _path(key))
        tmp = None
        STATS["stores"] += 1
    except (OSError, TypeError, ValueError):
        pass
    finally:
        if tmp is not None:  # a write that failed half-way leaves no stray .tmp file
            try:
                os.unlink(tmp)
            except OSError:
                pass


def count_unusable_hit() -> None:
    """Called by the agent when a loaded entry fails schema validation, so it is counted as a miss."""
    STATS["hits"] -= 1
    STATS["misses"] += 1
