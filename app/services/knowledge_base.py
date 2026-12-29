"""
Knowledge base of reviewed flood reports (RQ3 prototype, docs/thi_nghiem/RQ3_KB_DESIGN.md).

Why: the Perception agent is the only LLM call, and it re-extracts the same reviewed news on every
query. The KB stores reviewed hazards with their source, posting time, reliability and an expiry, so
a query whose streets are all covered by live, approved entries skips the LLM, and an expired report
stops being avoided.

Rules fixed in the design:
  * only `approved` entries are ever used; `pending` and `rejected` never reach a query;
  * a query is a KB hit only when the rules find at least one street and EVERY street has a live,
    approved entry; otherwise the whole query goes down the normal Gemini path (no mixing);
  * an entry is live while now < expires_at, and its reliability is within the configured level.

Off by default (settings.KB_ENABLED = false), so the frozen RQ1 behaviour is untouched. A broken or
unreadable KB file is treated as empty; the KB can never fail a run. Time is always passed in, so
tests and experiments can use a fake clock.
"""
import json
import os
import re
import tempfile
import unicodedata
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

from app.core.settings import settings

PENDING, APPROVED, REJECTED = "pending", "approved", "rejected"


_PREFIXES = ("tuyến đường ", "tuyen duong ", "đường ", "duong ", "phố ", "pho ", "tuyến ", "tuyen ")


def fold_key(name: str) -> str:
    """Accent-free, lower-case street key without the 'đường/phố/tuyến' prefix.

    The prefix is cut BEFORE the accents are removed, so the surnames 'Dương', 'Phó' and 'Tuyên' keep their first word
    ('Dương Đình Hội' -> 'duong dinh hoi'); a prefix typed without accents ('Duong Nguyen Van Linh') is still cut.
    """
    text = " ".join(unicodedata.normalize("NFC", (name or "").lower()).split())
    for prefix in _PREFIXES:
        if text.startswith(prefix):
            text = text[len(prefix):]
            break
    text = unicodedata.normalize("NFD", text.replace("đ", "d"))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return " ".join(text.split())


class KBValidationError(ValueError):
    """A hazard failed the checks run when it is added to the KB; nothing is stored."""

    def __init__(self, problems: List[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


MAX_RADIUS_M = 2000.0


def _radius(hazard: Dict[str, Any]) -> float:
    """Radius of a hazard: the default only when it is missing (None); 0 or a negative number stays and fails the range check."""
    raw = hazard.get("radius_m")
    return float(settings.DEFAULT_HAZARD_RADIUS_M if raw is None else raw)


def validate_hazard(hazard: Dict[str, Any], source_text: Optional[str] = None) -> List[str]:
    """Problems that keep a hazard out of the KB: no street, coordinates missing or outside Ho Chi Minh City,
    a radius that is not in (0, MAX_RADIUS_M], and, when the source text is given, a street name that does not
    appear in it verbatim (accent- and case-insensitive). The last check is the anti-hallucination gate: a name the
    article never wrote is not stored. An abbreviated but correct name is also refused; a person can add it by hand."""
    from app.services.geocoding_service import _in_hcmc  # lazy: keeps this module light to import

    problems: List[str] = []
    street = (hazard.get("street") or "").strip()
    if not street:
        problems.append("empty street")
    try:
        lat, lon = float(hazard["lat"]), float(hazard["lon"])
        if not _in_hcmc(lat, lon):
            problems.append("coordinates outside Ho Chi Minh City")
    except (KeyError, TypeError, ValueError):
        problems.append("missing or invalid coordinates")
    try:
        radius = _radius(hazard)
        if not 0 < radius <= MAX_RADIUS_M:
            problems.append(f"radius {radius:g} m outside (0, {MAX_RADIUS_M:g}]")
    except (TypeError, ValueError):
        problems.append("invalid radius")
    if source_text is not None and street:
        pattern = rf"(?<!\w){re.escape(fold_key(street))}(?!\w)"
        if not re.search(pattern, fold_key(source_text)):
            problems.append("street name not in the source text")
    return problems


def _aware(dt: datetime) -> datetime:
    """A naive datetime is read as UTC, the same rule parse_time applies to stored timestamps."""
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def parse_time(value: str) -> datetime:
    return _aware(datetime.fromisoformat(value))


def ttl_hours(reason: Optional[str]) -> float:
    """Default time-to-live from the stated cause (tide floods last longer than rain floods)."""
    return settings.KB_TTL_TIDE_H if "trieu" in fold_key(reason or "") else settings.KB_TTL_DEFAULT_H


@dataclass
class KBEntry:
    street: str
    lat: float
    lon: float
    posted_at: str
    expires_at: str
    radius_m: float = settings.DEFAULT_HAZARD_RADIUS_M
    ward: Optional[str] = None
    district: Optional[str] = None
    location_description: Optional[str] = None
    depth_cm: Optional[float] = None
    severity: Optional[str] = None
    reason: Optional[str] = None
    time_window: Optional[str] = None
    source_url: Optional[str] = None
    outlet: Optional[str] = None
    excerpt: Optional[str] = None
    reliability: int = 3  # 1 official or >= 2 sources, 2 one major outlet, 3 social or unchecked
    review_status: str = PENDING
    reviewer: Optional[str] = None
    reviewed_at: Optional[str] = None
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])

    def is_live(self, now: datetime, max_reliability: int) -> bool:
        return (self.review_status == APPROVED and self.reliability <= max_reliability
                and _aware(now) < parse_time(self.expires_at))

    def to_hazard(self) -> Dict[str, Any]:
        """Same shape as the hazards Perception builds, so Reasoning and Reflector see no difference."""
        return {
            "street": self.street, "lat": self.lat, "lon": self.lon, "radius_m": self.radius_m,
            "geocode_source": "kb", "ward": self.ward, "district": self.district,
            "location_description": self.location_description, "depth_cm": self.depth_cm,
            "time_window": self.time_window, "severity": self.severity, "reason": self.reason,
            "kb_id": self.id,
        }


def _check_entry(e: "KBEntry") -> None:
    """Raise ValueError/TypeError when a stored line would break every later query (bad time, number or status).
    Without this, one line with a malformed `expires_at` made live_entries() fail for the whole KB."""
    parse_time(e.posted_at)
    parse_time(e.expires_at)
    float(e.lat), float(e.lon), float(e.radius_m)
    if e.review_status not in (PENDING, APPROVED, REJECTED):
        raise ValueError(f"unknown review status {e.review_status!r}")
    if e.reliability not in (1, 2, 3):
        raise ValueError(f"unknown reliability {e.reliability!r}")


def corridor_distance_m(point: Tuple[float, float], a: Tuple[float, float], b: Tuple[float, float]) -> float:
    """Distance in metres from `point` to the segment a-b (local equirectangular projection, fine at city scale)."""
    import math

    lat0 = math.radians((a[0] + b[0]) / 2)

    def xy(p: Tuple[float, float]) -> Tuple[float, float]:
        return ((p[1] - a[1]) * 111320.0 * math.cos(lat0), (p[0] - a[0]) * 110540.0)

    px, py = xy(point)
    bx, by = xy(b)
    seg2 = bx * bx + by * by
    t = 0.0 if seg2 == 0 else max(0.0, min(1.0, (px * bx + py * by) / seg2))
    return math.hypot(px - t * bx, py - t * by)


@dataclass
class Lookup:
    hit: bool
    hazards: List[Dict[str, Any]]
    missing: List[str]  # streets of the query with no live approved entry


class KnowledgeBase:
    def __init__(self, path: str):
        self.path = path
        self.entries: List[KBEntry] = []
        self._load()

    # --- storage ---------------------------------------------------------------------------
    def _load(self) -> None:
        self.entries = []
        try:
            with open(self.path, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        entry = KBEntry(**json.loads(line))
                        _check_entry(entry)
                        self.entries.append(entry)
                    except (ValueError, TypeError, KeyError):
                        continue  # a broken line is skipped, never fatal
        except OSError:
            pass

    def save(self) -> None:
        """Atomic rewrite of the whole file."""
        folder = os.path.dirname(os.path.abspath(self.path))
        os.makedirs(folder, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=folder, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                for e in self.entries:
                    f.write(json.dumps(asdict(e), ensure_ascii=False) + "\n")
            os.replace(tmp, self.path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)

    # --- review workflow -------------------------------------------------------------------
    def add_pending(self, hazard: Dict[str, Any], posted_at: str, *, source_url: Optional[str] = None,
                    outlet: Optional[str] = None, excerpt: Optional[str] = None,
                    source_text: Optional[str] = None) -> KBEntry:
        """New entries are always pending; they influence nothing until a person approves them.
        Raises KBValidationError (and stores nothing) when validate_hazard finds a problem; pass the article text as
        `source_text` to also require that the street name appears in it."""
        problems = validate_hazard(hazard, source_text)
        if problems:
            raise KBValidationError(problems)
        entry = KBEntry(
            street=hazard["street"], lat=float(hazard["lat"]), lon=float(hazard["lon"]),
            radius_m=_radius(hazard),
            ward=hazard.get("ward"), district=hazard.get("district"),
            location_description=hazard.get("location_description"), depth_cm=hazard.get("depth_cm"),
            severity=hazard.get("severity"), reason=hazard.get("reason"), time_window=hazard.get("time_window"),
            source_url=source_url, outlet=outlet, excerpt=excerpt, posted_at=posted_at,
            expires_at=(parse_time(posted_at) + timedelta(hours=ttl_hours(hazard.get("reason")))).isoformat(),
        )
        self.entries.append(entry)
        return entry

    def _get(self, entry_id: str) -> KBEntry:
        for e in self.entries:
            if e.id == entry_id:
                return e
        raise KeyError(entry_id)

    def approve(self, entry_id: str, reviewer: str, reliability: int, now: datetime) -> KBEntry:
        if reliability not in (1, 2, 3):
            raise ValueError("reliability must be 1, 2 or 3")
        e = self._get(entry_id)
        e.review_status, e.reviewer, e.reliability, e.reviewed_at = APPROVED, reviewer, reliability, now.isoformat()
        return e

    def reject(self, entry_id: str, reviewer: str, now: datetime) -> KBEntry:
        e = self._get(entry_id)
        e.review_status, e.reviewer, e.reviewed_at = REJECTED, reviewer, now.isoformat()
        return e

    # --- query -----------------------------------------------------------------------------
    def live_entries(self, now: datetime, max_reliability: Optional[int] = None) -> List[KBEntry]:
        level = settings.KB_MAX_RELIABILITY if max_reliability is None else max_reliability
        return [e for e in self.entries if e.is_live(now, level)]

    def _live_by_street(self, now: datetime, max_reliability: Optional[int]) -> Dict[str, KBEntry]:
        live: Dict[str, KBEntry] = {}
        for e in self.live_entries(now, max_reliability):
            key = fold_key(e.street)
            best = live.get(key)
            if best is None or (parse_time(e.posted_at), -e.reliability) > (parse_time(best.posted_at), -best.reliability):
                live[key] = e
        return live

    def near(self, origin: Tuple[float, float], destination: Tuple[float, float], now: datetime,
             margin_m: float = 1000.0, max_reliability: Optional[int] = None) -> List[Dict[str, Any]]:
        """Realtime mode (not wired into Perception yet): live approved hazards whose circle comes within
        `margin_m` of the straight origin-destination corridor. Needs no news text, so an expired entry simply
        stops being returned. margin_m is a proposal to confirm."""
        out = []
        for e in self._live_by_street(now, max_reliability).values():
            if corridor_distance_m((e.lat, e.lon), origin, destination) <= margin_m + e.radius_m:
                out.append(e.to_hazard())
        return out

    def lookup(self, streets: List[str], now: datetime, max_reliability: Optional[int] = None) -> Lookup:
        """Hit only when there is at least one street and every street has a live approved entry.
        Several live entries for one street: the newest report wins, then the better reliability."""
        live = self._live_by_street(now, max_reliability)
        wanted: List[str] = []
        for s in streets:
            k = fold_key(s)
            if k and k not in wanted:
                wanted.append(k)
        missing = [k for k in wanted if k not in live]
        if not wanted or missing:
            return Lookup(False, [], missing)
        return Lookup(True, [live[k].to_hazard() for k in wanted], [])


_PAREN_RE = re.compile(r"\([^)]*\)")  # "(quận Bình Tân)": an administrative aside, never part of a street name
# "các tuyến đường như: A, B và C": a list the collector's rules only read when the noun is followed by a name
_LIST_INTRO_RE = re.compile(r"\b(tuyến đường|đường|phố|tuyến)\s+(?:như|gồm có|gồm|là)\s*:?\s*", re.IGNORECASE)


def _for_street_rules(sentence: str) -> str:
    return _LIST_INTRO_RE.sub(r"\1 ", _PAREN_RE.sub(" ", sentence))


def extract_query_streets(text: str) -> List[str]:
    """Streets named in the news text by the rule extractor of the collection layer (no LLM).

    The text is a flood report the user supplied, so every sentence is read (the collector reads only sentences that
    contain a flood keyword), and "đường như: A, B (quận X), C" lists are unfolded. A street that is named but not
    in the KB still makes the lookup miss, by design: Perception then decides whether it is a hazard."""
    from app.ingestion import news_collector as nc  # lazy: the collector pulls in `requests`

    sents = [_for_street_rules(s) for s in nc.sentences([p for p in text.splitlines() if p.strip()])]
    return nc.find_streets(sents, nc.load_gazetteer_names(), flood_only=False)


_KB: Optional[Tuple[Tuple[Any, ...], KnowledgeBase]] = None


def _file_signature(path: str) -> Tuple[Any, ...]:
    try:
        st = os.stat(path)
        return (path, st.st_mtime_ns, st.st_size, st.st_ino)
    except OSError:
        return (path, None)


def get_kb() -> KnowledgeBase:
    """Process-wide KB for the configured path. Reloaded when the path setting changes or when the file itself changes
    (save() replaces it atomically, so its inode and mtime change); one os.stat per call."""
    global _KB
    sig = _file_signature(settings.KB_PATH)
    if _KB is None or _KB[0] != sig:
        _KB = (sig, KnowledgeBase(settings.KB_PATH))
    return _KB[1]


def try_lookup(news_text: str, now: Optional[datetime] = None) -> Lookup:
    """Perception's single entry point. Never raises: any failure is a miss."""
    try:
        streets = extract_query_streets(news_text)
        return get_kb().lookup(streets, now or datetime.now(timezone.utc))
    except Exception:
        return Lookup(False, [], [])
