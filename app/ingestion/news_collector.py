"""
News collection layer (RQ1 gap 2.5): fetches flood news about Ho Chi Minh City from public RSS
feeds and writes candidates in the schema of data/news_candidates.json.

Pipeline, no LLM anywhere:
  1. read each outlet's RSS feed (RSS 2.0 or Atom; gzip bodies without a header are handled)
  2. keep items whose title or summary reports flooding (figurative "ngập tràn", "rừng ngập mặn"
     and the like are rejected) and that were published inside the time window
  3. fetch the article (robots.txt respected, one request per second), keep it only if the
     article itself places the flood in Ho Chi Minh City
  4. pull out street names with rules ("đường X", "Quốc lộ N", gazetteer names in flood sentences)
     and copy one sentence verbatim from the article as the excerpt
  5. drop URLs and titles already collected, then hand the rest back for a human pass

The output is a candidate list, not ground truth: a person still checks the streets and the event
date before an article becomes a scenario (scripts/build_scenarios_from_news.py).
"""
import gzip
import html
import json
import os
import re
import time
import unicodedata
import urllib.robotparser
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from typing import Any, Dict, Iterable, List, Optional
from urllib.parse import urlsplit, urlunsplit

import requests

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
USER_AGENT = "Mozilla/5.0 (compatible; flood-news-collector/0.1)"
REQUEST_INTERVAL_S = 1.0
VN_TZ = timezone(timedelta(hours=7))

# Feeds checked on 2026-12-01. VietnamPlus and Tiền Phong answer with a gzip body and no
# Content-Encoding header, which fetch() unpacks.
FEEDS: List[Dict[str, str]] = [
    {"outlet": "VnExpress", "url": "https://vnexpress.net/rss/thoi-su.rss"},
    {"outlet": "Tuổi Trẻ", "url": "https://tuoitre.vn/rss/thoi-su.rss"},
    {"outlet": "SGGP", "url": "https://www.sggp.org.vn/rss/xahoi-5.rss"},
    {"outlet": "VOV", "url": "https://vov.vn/rss/xa-hoi.rss"},
    {"outlet": "VietNamNet", "url": "https://vietnamnet.vn/rss/thoi-su.rss"},
    {"outlet": "Thanh Niên", "url": "https://thanhnien.vn/rss/thoi-su.rss"},
    {"outlet": "Znews", "url": "https://znews.vn/rss/xa-hoi.rss"},
    {"outlet": "VTC News", "url": "https://vtcnews.vn/rss/thoi-su.rss"},
    {"outlet": "VietnamPlus", "url": "https://www.vietnamplus.vn/rss/xahoi-5.rss"},
    {"outlet": "Tiền Phong", "url": "https://tienphong.vn/rss/xa-hoi-2.rss"},
]


def fold(text: str) -> str:
    """Lower-case, accent-free text for matching (đ -> d)."""
    text = text.lower().replace("đ", "d")
    text = unicodedata.normalize("NFD", text)
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


# --- filters ---------------------------------------------------------------------------------

# "ngập" in its literal sense; the lookahead drops idioms and mangrove forests
_FLOOD_RE = re.compile(
    # "ngập" reported as an event: not "chống/xóa/giảm/phòng ngập" (projects), not "nguy cơ ngập" (forecasts)
    r"(?<!chong )(?<!xoa )(?<!giam )(?<!phong )(?<!nguy co )"
    r"\bngap\b(?!\s+(?:tran|ngung|man|ngua|dau|trong|lut\s+thong\s+tin))|\btrieu\s+cuong\b"
)
# Places outside the city; a title naming one of them (and not the city) is about somewhere else
_ELSEWHERE_RE = re.compile(
    r"\bha\s+noi\b|\bda\s+nang\b|\bhue\b|\bnha\s+trang\b|\bquang\s+(?:ngai|nam|tri|binh|ninh)\b|\bgia\s+lai\b"
    r"|\bkhanh\s+hoa\b|\bbinh\s+dinh\b|\bquy\s+nhon\b|\bphu\s+yen\b|\bdak\s+lak\b|\bhai\s+phong\b|\bcan\s+tho\b"
    r"|\bnghe\s+an\b|\bha\s+tinh\b|\bthanh\s+hoa\b|\bmien\s+(?:trung|bac|tay)\b|\btay\s+nguyen\b"
)
_HCMC_RE = re.compile(
    r"\btp\.?\s*hcm\b|\btphcm\b|\bthanh\s+pho\s+ho\s+chi\s+minh\b|\bsai\s+gon\b|\bthu\s+duc\b"
    r"|\bquan\s+(?:[1-9]|1[0-2])\b|\bbinh\s+thanh\b|\bgo\s+vap\b|\btan\s+binh\b|\btan\s+phu\b"
    r"|\bphu\s+nhuan\b|\bbinh\s+tan\b|\bnha\s+be\b|\bbinh\s+chanh\b|\bhoc\s+mon\b|\bcu\s+chi\b|\bcan\s+gio\b"
)


def is_flood_text(text: str) -> bool:
    return bool(_FLOOD_RE.search(fold(text)))


def mentions_hcmc(text: str) -> bool:
    return bool(_HCMC_RE.search(fold(text)))


def flood_type(text: str) -> Optional[str]:
    t = fold(text)
    tide, rain = "trieu cuong" in t, bool(re.search(r"\bmua\b", t))
    if tide and rain:
        return "cả hai"
    return "triều cường" if tide else ("mưa" if rain else None)


_DEPTH_RE = re.compile(
    r"ngập\s+(?:sâu\s+)?(?:khoảng\s+|từ\s+)?(\d+(?:[.,]\d+)?(?:\s*[-–]\s*\d+(?:[.,]\d+)?)?\s*(?:cm|m)\b)"
    r"|(ngang|nửa|quá|gần)\s+(bánh\s+xe|đầu\s+gối|yên\s+xe|ống\s+quyển|thắt\s+lưng)",
    re.IGNORECASE,
)


def depth_phrase(text: str) -> Optional[str]:
    m = _DEPTH_RE.search(text)
    if not m:
        return None
    return m.group(1) if m.group(1) else f"{m.group(2)} {m.group(3)}"


# --- feeds -----------------------------------------------------------------------------------

def _unescape(text: Optional[str]) -> str:
    # some feeds double-escape (&amp;apos;), and descriptions often carry HTML
    text = html.unescape(html.unescape(text or ""))
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()


def parse_date(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    value = value.strip()
    try:
        dt = parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError):
        dt = None
    if dt is None:
        for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S", "%m/%d/%Y %I:%M:%S %p", "%Y-%m-%d %H:%M:%S"):
            try:
                dt = datetime.strptime(value.replace("Z", "+00:00") if "%z" in fmt else value, fmt)
                break
            except ValueError:
                continue
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=VN_TZ)


def parse_feed(body: bytes) -> List[Dict[str, Any]]:
    """Items of an RSS 2.0 or Atom feed as {title, link, summary, published}."""
    root = ET.fromstring(body)
    items = []
    for it in root.iter():
        tag = it.tag.rsplit("}", 1)[-1]
        if tag not in ("item", "entry"):
            continue
        fields = {c.tag.rsplit("}", 1)[-1]: c for c in it}
        link = fields.get("link")
        href = (link.text or link.get("href") or "").strip() if link is not None else ""
        text_of = lambda *names: next((fields[n].text for n in names if n in fields and fields[n].text), None)
        items.append({
            "title": _unescape(text_of("title")),
            "link": href,
            "summary": _unescape(text_of("description", "summary", "content")),
            "published": parse_date(text_of("pubDate", "published", "updated", "date")),
        })
    return items


# --- articles --------------------------------------------------------------------------------

class _ArticleParser(HTMLParser):
    """
    Text blocks and the publication time of a news article page.

    Street names often sit outside <p>: in photo captions (<figcaption>, <span class="fig">) and, on
    older pages, as bare text in a <div>. Every block tag therefore opens its own buffer and text goes
    to the innermost open block, so a <div> contributes only the text that is directly inside it.
    Page chrome (header, nav, footer, aside, forms) is skipped.
    """

    BLOCKS = {"p", "div", "figcaption", "td", "h1", "h2", "h3", "blockquote", "section", "article"}
    SKIP = {"script", "style", "noscript", "header", "nav", "footer", "aside", "form", "button", "select", "svg"}
    CAPTION_CLASS = re.compile(r"\b(?:fig|caption|sapo|lead|desc)", re.IGNORECASE)

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks: List[str] = []
        self.lead: Optional[str] = None
        self.published: Optional[str] = None
        self._skip = 0
        self._stack: List[tuple] = []  # (tag, buffer, is_lead_candidate)

    def _open(self, tag, lead_candidate):
        self._stack.append((tag, [], lead_candidate))

    def _close(self, tag):
        # close up to and including the most recent `tag`; tolerate unclosed inner tags
        for k in range(len(self._stack) - 1, -1, -1):
            if self._stack[k][0] == tag:
                for t, buf, lead_candidate in reversed(self._stack[k:]):
                    text = re.sub(r"\s+", " ", "".join(buf)).strip()
                    if len(text) > 30 and text not in self.blocks:
                        self.blocks.append(text)
                        if lead_candidate and self.lead is None and len(text) > 60:
                            self.lead = text
                del self._stack[k:]
                return

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in self.SKIP:
            self._skip += 1
        elif self._skip:
            return
        elif tag in self.BLOCKS:
            self._open(tag, tag in ("p", "h2") or bool(self.CAPTION_CLASS.search(a.get("class") or "")))
        elif tag == "span" and self.CAPTION_CLASS.search(a.get("class") or ""):
            self._open("span", False)
        elif tag == "br" and self._stack:
            self._stack[-1][1].append(" ")
        elif tag == "meta" and not self.published:
            key = a.get("property") or a.get("name") or a.get("itemprop") or ""
            if key in ("article:published_time", "pubdate", "datePublished", "dc.date.issued"):
                self.published = a.get("content")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self._skip = max(0, self._skip - 1)
        elif not self._skip and (tag in self.BLOCKS or tag == "span"):
            self._close(tag)

    def handle_data(self, data):
        if not self._skip and self._stack:
            self._stack[-1][1].append(data)


def parse_article(page: str) -> Dict[str, Any]:
    p = _ArticleParser()
    p.feed(page)
    p.close()
    return {"paragraphs": p.blocks, "lead": p.lead, "published": parse_date(p.published)}


def sentences(paragraphs: Iterable[str]) -> List[str]:
    out = []
    for para in paragraphs:
        out.extend(s.strip() for s in re.split(r"(?<=[.!?…])\s+(?=[A-ZĐÀ-Ỹ0-9\"“])", para) if s.strip())
    return out


# --- streets ---------------------------------------------------------------------------------

_STREET_TRIGGERS = {"đường", "phố", "tuyến"}
_ROAD_CLASSES = {("quốc", "lộ"): "Quốc lộ", ("tỉnh", "lộ"): "Tỉnh lộ", ("xa", "lộ"): "Xa lộ", ("đại", "lộ"): "Đại lộ"}
_NOT_STREETS = {"tphcm", "tp", "hcm", "tp hcm", "sai gon", "thanh pho", "ubnd", "so", "ho chi minh",
                "quoc", "tinh", "xa", "dai"}  # a road-class word cut off from its "lộ"
# Administrative words that end a street name: "Nguyễn Duy Trinh (TP Thủ Đức)", "Huỳnh Tấn Phát, Q.7"
_STOP_TOKENS = {"tp", "tphcm", "hcm", "q", "p", "quận", "phường", "huyện", "xã", "thành", "tx", "ubnd"}
_LIST_SEPARATORS = {",", "và", "-", "–", "/", "&"}


def _is_name_token(tok: str) -> bool:
    return (tok[0].isupper() or tok[0].isdigit()) and tok.lower() not in _STOP_TOKENS


def _name_run(tokens: List[str], i: int, max_len: int) -> List[str]:
    """Capitalised (or numeric) tokens starting at i, at most max_len of them."""
    run = []
    while i + len(run) < len(tokens) and len(run) < max_len and _is_name_token(tokens[i + len(run)]):
        run.append(tokens[i + len(run)])
    return run


def rule_streets(sentence: str) -> List[str]:
    """Street names introduced by 'đường/phố/tuyến X' (lists with ',' or 'và' included) or 'Quốc lộ N'."""
    # every punctuation mark is its own token, so a name never runs across "(", "/" or "."
    tokens = re.findall(r"\w+|[^\w\s]", sentence)
    names, i = [], 0
    while i < len(tokens):
        low = tokens[i].lower()
        pair = (low, tokens[i + 1].lower()) if i + 1 < len(tokens) else None
        if pair in _ROAD_CLASSES:
            run = _name_run(tokens, i + 2, 2)
            if run:
                names.append(f"{_ROAD_CLASSES[pair]} {' '.join(run)}")
            i += 2 + len(run)
            continue
        next_pair = (tokens[i + 1].lower(), tokens[i + 2].lower()) if i + 2 < len(tokens) else None
        if low in _STREET_TRIGGERS and next_pair not in _ROAD_CLASSES:
            j = i + 1
            if j + 1 < len(tokens) and tokens[j].lower() == "số" and tokens[j + 1][0].isdigit():
                names.append(f"Đường số {tokens[j + 1]}")
                i = j + 2
                continue
            run = _name_run(tokens, j, 5)
            while run:
                names.append(" ".join(run))
                j += len(run)
                if j + 1 < len(tokens) and tokens[j] in _LIST_SEPARATORS:
                    run = _name_run(tokens, j + 1, 5)
                    if run:
                        j += 1
                else:
                    run = []
            i = max(j, i + 1)
            continue
        i += 1
    return names


def load_gazetteer_names(path: Optional[str] = None) -> List[str]:
    path = path or os.path.join(ROOT, "data", "hcmc_flood_blackspots.json")
    with open(path, encoding="utf-8") as f:
        return sorted({s["street"] for s in json.load(f)["blackspots"]})


_SHORT_CODE_RE = re.compile(r"[a-z]\d{1,2}|\d{1,2}[a-z]")  # folded road codes such as "d2", "n1", "3a"


def find_streets(sents: List[str], gazetteer: List[str], flood_only: bool = True) -> List[str]:
    """Streets named in flood sentences: rule matches first, then gazetteer names found verbatim.

    flood_only=False reads every sentence: for text already known to be a flood report (a user's news context),
    where a sentence may say "nước lênh láng" or "biển nước" without the keyword the collector filters on. Only then
    is a two-character road code ("D2", "N1") kept; the collector's own use (flood_only=True) is unchanged."""
    found: List[str] = []
    seen = set()

    def add(name):
        key = fold(name)
        is_district = bool(_HCMC_RE.fullmatch(key))  # "Bình Thạnh", "Thủ Đức" are places, not streets
        if key and key not in seen and key not in _NOT_STREETS and not is_district \
                and (len(key) > 2 or (not flood_only and _SHORT_CODE_RE.fullmatch(key))):
            seen.add(key)
            found.append(name)

    flood_sents = [s for s in sents if is_flood_text(s)] if flood_only else list(sents)
    for s in flood_sents:
        for name in rule_streets(s):
            add(name)
    folded = [fold(s) for s in flood_sents]
    for g in gazetteer:
        pat = re.compile(rf"(?<!\w){re.escape(fold(g))}(?!\w)")
        if any(pat.search(s) for s in folded):
            add(g)
    return found


def pick_excerpt(sents: List[str], streets: List[str]) -> Optional[str]:
    """First flood sentence naming a street, else the first flood sentence; copied verbatim."""
    flood_sents = [s for s in sents if is_flood_text(s)]
    keys = [fold(s) for s in streets]
    for s in flood_sents:
        if any(k in fold(s) for k in keys):
            return s
    return flood_sents[0] if flood_sents else None


# --- collection ------------------------------------------------------------------------------

def canonical_url(url: str) -> str:
    p = urlsplit(url.strip())
    return urlunsplit((p.scheme.lower() or "https", p.netloc.lower().removeprefix("www."), p.path.rstrip("/"), "", ""))


class Fetcher:
    """Polite HTTP: generic user agent, robots.txt, one request per REQUEST_INTERVAL_S."""

    def __init__(self, session: Optional[requests.Session] = None, interval_s: float = REQUEST_INTERVAL_S):
        self.session = session or requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT
        self.interval_s = interval_s
        self._last = 0.0
        self._robots: Dict[str, urllib.robotparser.RobotFileParser] = {}

    def allowed(self, url: str) -> bool:
        p = urlsplit(url)
        host = f"{p.scheme}://{p.netloc}"
        if host not in self._robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                r = self.get(f"{host}/robots.txt", check_robots=False)
                rp.parse(r.decode("utf-8", "replace").splitlines())
            except requests.RequestException:
                rp.parse([])  # robots.txt unreachable: nothing is disallowed
            self._robots[host] = rp
        return self._robots[host].can_fetch(USER_AGENT, url)

    def get(self, url: str, check_robots: bool = True) -> bytes:
        if check_robots and not self.allowed(url):
            raise PermissionError(f"robots.txt disallows {url}")
        wait = self.interval_s - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.monotonic()
        r = self.session.get(url, timeout=15)
        r.raise_for_status()
        body = r.content
        if body[:2] == b"\x1f\x8b":
            body = gzip.decompress(body)
        return body


def review_hints(located: List[str], body: str, streets: List[str]) -> List[str]:
    """Reasons a reviewer may reject the article; rules cannot tell a flood event from talk about floods."""
    hints = []
    if all(re.search(r"\bdu bao\b|\bco the gay\b|\bnguy co\b|\bse\b", fold(s)) for s in located):
        hints.append("forecast: every sentence placing the flood is a forecast")
    if re.search(r"\bdu an\b|\bcong ngan trieu\b|\bchong ngap\b|\bxoa ngap\b", fold(body)):
        hints.append("infrastructure: the article discusses flood-control works")
    if not streets:
        hints.append("no_street: no street name found, so it cannot become a scenario as is")
    return hints


def build_candidate(item: Dict[str, Any], outlet: str, article: Dict[str, Any],
                    gazetteer: List[str], used_streets: Iterable[str]) -> Optional[Dict[str, Any]]:
    """Candidate in the news_candidates.json schema, or None when the article is not an HCMC flood report."""
    sents = sentences(article["paragraphs"])
    body = " ".join(article["paragraphs"])
    title = item["title"]
    # the title and the lead paragraph say where the story happens; street names alone cannot,
    # because many streets (Điện Biên Phủ, Phạm Văn Đồng...) exist in several cities
    first_block = article["paragraphs"][0] if article["paragraphs"] else ""
    lead = title + " " + (article.get("lead") or first_block)
    if _ELSEWHERE_RE.search(fold(lead)) and not mentions_hcmc(lead):
        return None
    if not mentions_hcmc(title + " " + body):
        return None
    # the flood itself must be placed in the city: one flood sentence (or the title) names the city
    # or a street from the city's blackspot list; a passing mention of TP.HCM elsewhere is not enough
    gz_patterns = [re.compile(rf"(?<!\w){re.escape(fold(g))}(?!\w)") for g in gazetteer]
    located = [
        s for s in [title] + sents
        if is_flood_text(s) and (mentions_hcmc(s) or any(p.search(fold(s)) for p in gz_patterns))
    ]
    if not located:
        return None
    streets = find_streets(sents, gazetteer)
    excerpt = pick_excerpt(sents, streets)
    if excerpt is None:
        return None
    published = article["published"] or item["published"]
    if published is None:
        return None
    published = published.astimezone(VN_TZ)
    gz = {fold(g) for g in gazetteer}
    used = {fold(u) for u in used_streets}
    return {
        "id": None,
        "url": item["link"],
        "outlet": outlet,
        "title": item["title"],
        "published_date": published.strftime("%d/%m/%Y"),
        "year": published.year,
        "event_date": published.strftime("%Y-%m-%d"),
        "event_group": published.strftime("%Y-%m-%d"),
        "flood_type": flood_type(body),
        "streets": streets,
        "streets_in_gazetteer": [s for s in streets if fold(s) in gz],
        "streets_already_in_scenarios": [s for s in streets if fold(s) in used],
        "excerpt": excerpt,
        "depth": depth_phrase(body),
        "cause": None,
        # titles state forecasts as facts, so only body sentences decide the forecast hint
        "review_hints": review_hints([s for s in located if s != title] or located, body, streets),
        "verification": {
            "collected_by": "app/ingestion/news_collector.py",
            "excerpt_copied_verbatim_from_article": True,
            "event_date_assumed_equal_to_publication_date": True,
            "streets_checked_by_human": False,
        },
    }


def collect(fetcher: Fetcher, feeds: List[Dict[str, str]], gazetteer: List[str], used_streets: Iterable[str],
            seen_urls: Iterable[str], seen_titles: Iterable[str], since: datetime,
            log=print) -> List[Dict[str, Any]]:
    seen_urls = {canonical_url(u) for u in seen_urls}
    seen_titles = {fold(t) for t in seen_titles}
    used_streets = list(used_streets)
    out = []
    for feed in feeds:
        try:
            items = parse_feed(fetcher.get(feed["url"]))
        except (requests.RequestException, ET.ParseError, PermissionError, OSError) as e:
            log(f"  ! {feed['outlet']}: feed unavailable ({e})")
            continue
        kept = 0
        for item in items:
            if not item["link"] or (item["published"] and item["published"] < since):
                continue
            if not is_flood_text(item["title"] + " " + item["summary"]):
                continue
            url, title = canonical_url(item["link"]), fold(item["title"])
            if url in seen_urls or title in seen_titles:
                continue
            seen_urls.add(url)
            seen_titles.add(title)
            try:
                article = parse_article(fetcher.get(item["link"]).decode("utf-8", "replace"))
            except (requests.RequestException, PermissionError, OSError) as e:
                log(f"  ! {item['link']}: {e}")
                continue
            cand = build_candidate(item, feed["outlet"], article, gazetteer, used_streets)
            if cand:
                out.append(cand)
                kept += 1
        log(f"  {feed['outlet']}: {len(items)} item(s) in feed, {kept} HCMC flood candidate(s)")
    return out
