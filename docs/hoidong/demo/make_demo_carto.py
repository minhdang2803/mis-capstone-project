"""
Make demo_carto.html: demo.html with the CARTO Basemaps key filled in, so the map uses the CARTO
Voyager basemap instead of the Esri fallback.

The key is read from CARTO_API_KEY in the repo's .env. demo_carto.html holds the key and is listed in
.gitignore; never commit it. No OSRM or Gemini call is made; demo.html is only copied and edited.

Usage:
  .venv/bin/python docs/hoidong/demo/make_demo_carto.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PLACEHOLDER = "'/*CARTO_KEY*/'"


def read_key():
    key = os.environ.get("CARTO_API_KEY", "").strip()
    if not key and os.path.exists(os.path.join(ROOT, ".env")):
        for line in open(os.path.join(ROOT, ".env"), encoding="utf-8"):
            name, sep, value = line.strip().partition("=")
            if sep and name.strip() == "CARTO_API_KEY":
                key = value.strip().strip("'\"")
    return key


def main():
    key = read_key()
    if not key:
        sys.exit("CARTO_API_KEY is missing from .env")
    html = open(os.path.join(HERE, "demo.html"), encoding="utf-8").read()
    if html.count(PLACEHOLDER) != 1:
        sys.exit("demo.html has no CARTO_KEY placeholder; rebuild it from template.html")
    out = os.path.join(HERE, "demo_carto.html")
    open(out, "w", encoding="utf-8").write(html.replace(PLACEHOLDER, json.dumps(key)))
    print("Wrote", out, "(contains the key: do not commit)")


if __name__ == "__main__":
    main()
