"""Download The MileLion's credit card reviews (2025 onwards) and 2026 strategy post
through the site's public WordPress REST API. Skips files already downloaded.
robots.txt allows these paths; requests are spaced 1.2 s apart."""
import json, re
from common import RAW, get

API = "https://milelion.com/wp-json/wp/v2"
out = RAW / "milelion"; (out / "posts").mkdir(parents=True, exist_ok=True)

idx_file = out / "reviews_index.json"
if not idx_file.exists():
    idx_file.write_bytes(get(f"{API}/pages/298"))          # milelion.com/credit-card-reviews/
idx = json.loads(idx_file.read_text())["content"]["rendered"]

slugs = []
for url, year, slug in re.findall(r'href="(https://milelion.com/(20\d\d)/\d\d/\d\d/([^/"]+)/)"', idx):
    if "review" in slug and int(year) >= 2025 and slug not in slugs:
        slugs.append(slug)
for slug in slugs:
    f = out / "posts" / f"{slug}.json"
    if not f.exists():
        f.write_bytes(get(f"{API}/posts?slug={slug}&_fields=id,date,modified,link,title,content"))
strat = out / "strategy_2026.json"
if not strat.exists():
    strat.write_bytes(get(f"{API}/posts?slug=the-milelions-2026-credit-card-strategy&_fields=date,link,title,content"))
print(f"{len(slugs)} reviews in {out}")
