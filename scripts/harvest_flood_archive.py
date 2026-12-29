"""
Harvests HCMC flood articles from news archive sitemaps (no LLM). Reuses the collector's fetcher,
robots.txt handling and parsing. Output: one JSON line per article that reports flooding in HCMC
and names at least one street in a flood sentence.

Usage: python scripts/harvest_flood_archive.py --out .cache/articles.jsonl
"""
import argparse
import json
import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.ingestion import news_collector as nc

YEARS = range(2017, 2027)
RAINY = range(5, 12)
_SLUG_HCM = re.compile(r"tphcm|tp-hcm|sai-gon|thu-duc|binh-thanh|go-vap|binh-tan|tan-binh|nha-be|binh-chanh|trieu-cuong|-quan-\d")
_SLUG_BAD = re.compile(r"ngap-tran|ngap-man|ngap-ngung|ngap-trong|chong-ngap|du-an|giai-phap|du-bao")


def slug_ok(url):
    slug = url.rsplit("/", 1)[-1].lower()
    if not re.search(r"ngap|trieu-cuong", slug) or _SLUG_BAD.search(slug):
        return False
    if nc._ELSEWHERE_RE.search(slug.replace("-", " ")) and not _SLUG_HCM.search(slug):
        return False
    return bool(_SLUG_HCM.search(slug)) or ("mua" in slug and "duong" in slug)


def sitemaps():
    out = {"SGGP": [], "Tuổi Trẻ": [], "Thanh Niên": [], "Dân trí": [], "VTC News": []}
    for y in YEARS:
        for m in range(1, 13):
            out["SGGP"].append(f"https://www.sggp.org.vn/sitemaps/news-{y}-{m}.xml")
            out["Dân trí"].append(f"https://dantri.com.vn/sitemaps/article-{y}-{m:02d}-01.xml")
        for m in RAINY:
            out["VTC News"].append(f"https://vtcnews.vn/sitemap-article-{m}-{y}.xml")
            for a, b in ((1, 5), (6, 10), (11, 15), (16, 20), (21, 25), (26, 30 if m in (6, 9, 11) else 31)):
                out["Tuổi Trẻ"].append(f"https://tuoitre.vn/StaticSitemaps/sitemaps-{y}-{m}-{a}-{b}.xml")
                out["Thanh Niên"].append(f"https://thanhnien.vn/sitemaps/sitemaps-{y}-{m}-{a}-{b}.xml")
    return out


def harvest(outlet, maps, done, sink, lock, limit):
    fetcher = nc.Fetcher()
    urls, miss = [], 0
    for sm in maps:
        try:
            body = fetcher.get(sm).decode("utf-8", "replace")
        except Exception:
            miss += 1
            continue
        urls += [u for u in re.findall(r"<loc>\s*([^<\s]+)", body) if slug_ok(u)]
    urls = list(dict.fromkeys(urls))[::-1][:limit]
    print(f"{outlet}: {len(urls)} candidate urls from {len(maps) - miss}/{len(maps)} sitemaps", flush=True)
    gaz = nc.load_gazetteer_names()
    kept = 0
    for url in urls:
        if url in done:
            continue
        try:
            page = fetcher.get(url).decode("utf-8", "replace")
            art = nc.parse_article(page)
        except Exception:
            continue
        sents = nc.sentences(art["paragraphs"])
        title = re.search(r"<title[^>]*>(.*?)</title>", page, re.S)
        title = nc._unescape(title.group(1)) if title else ""
        body = " ".join(sents)
        flood = [s for s in sents if nc.is_flood_text(s)]
        streets = nc.find_streets(sents, gaz)
        row = {"url": url, "outlet": outlet, "title": title,
               "published": art["published"].date().isoformat() if art["published"] else None,
               "flood": [], "hints": []}
        if flood and streets and nc.mentions_hcmc(title + " " + body):
            row["flood"] = [{"s": s, "streets": nc.find_streets([s], gaz)} for s in flood]
            row["flood"] = [f for f in row["flood"] if f["streets"]]
            row["hints"] = nc.review_hints(flood, body, streets)
            kept += 1
        with lock:
            sink.write(json.dumps(row, ensure_ascii=False) + "\n")
            sink.flush()
    print(f"{outlet}: done, {kept} with streets", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=900, help="max articles per outlet")
    args = ap.parse_args()
    done = set()
    if os.path.exists(args.out):
        done = {json.loads(line)["url"] for line in open(args.out, encoding="utf-8")}
    lock = threading.Lock()
    jobs = sitemaps()
    with open(args.out, "a", encoding="utf-8") as sink, ThreadPoolExecutor(len(jobs)) as pool:
        list(pool.map(lambda kv: harvest(kv[0], kv[1], done, sink, lock, args.limit), jobs.items()))


if __name__ == "__main__":
    main()
