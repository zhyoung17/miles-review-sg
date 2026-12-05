"""Shared helpers: polite HTTP GET and HTML-to-text."""
import html, re, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW, DATA, DOCS = ROOT / "raw", ROOT / "data", ROOT / "docs"
UA = "Mozilla/5.0 (compatible; miles-review-sg/1.0; personal research)"
_last = [0.0]

def get(url, delay=1.2):
    """GET with at least `delay` seconds between requests."""
    wait = delay - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json,text/html"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read()
    _last[0] = time.time()
    return body

def clean(fragment):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", fragment))).strip()

def table_rows(table_html):
    return [[clean(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
            for tr in re.findall(r"<tr.*?</tr>", table_html, re.S)]
