"""Download Seedly's credit card listing and every review for the cards in build_seedly.MAP,
through the public API the seedly.sg pages call. robots.txt has no rules; 1.2 s between requests."""
import json
from common import RAW, get
from build_seedly import MAP

API = "https://api.seedly.sg/api/v4/product"
out = RAW / "seedly"; (out / "reviews").mkdir(parents=True, exist_ok=True)
lst = out / "api_items_per200.json"
if not lst.exists():
    lst.write_bytes(get(f"{API}/items?category_slug=credit-cards&per=200"))
for pid in sorted({pid for _, pid, _, _ in MAP}):
    page = 1
    while True:
        f = out / "reviews" / f"reviews_{pid}_p{page}.json"
        if not f.exists():
            f.write_bytes(get(f"{API}/items/{pid}/reviews?sort%5Bby%5D=updated_at&sort%5Bdir%5D=desc&per=100&page={page}"))
        meta = json.loads(f.read_text()).get("meta", {}).get("pagination", {})
        if page >= (meta.get("totalPage") or 1):
            break
        page += 1
print("Seedly downloads in", out)
