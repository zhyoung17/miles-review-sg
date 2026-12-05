"""Pull each review's verdict, one-line summary and spec table, and the 2026 strategy
post's card lineup and best-card-per-category tables, into data/."""
import json, re
from common import RAW, DATA, clean, table_rows

reviews = []
for f in sorted((RAW / "milelion" / "posts").glob("*.json")):
    arr = json.loads(f.read_text())
    if not arr:
        continue
    d = arr[0]; c = d["content"]["rendered"]
    rec = {"slug": f.stem, "title": clean(d["title"]["rendered"]), "date": d["date"][:10],
           "modified": d["modified"][:10], "url": d["link"], "verdict": None, "spec": {}}
    for t in re.findall(r"<table.*?</table>", c, re.S):
        rs = table_rows(t); flat = " ".join(" ".join(r) for r in rs)
        if "MileLion Verdict" in flat and not rec.get("blurb"):
            ms = re.findall(r"☑\s*(Take It Or Leave It|Take It|Leave It)", flat)
            rec["verdict"] = ms[0] if ms else None
            if len(ms) > 1:
                rec["verdict_recurring"] = ms[1]
            single = [r[0] for r in rs if len(r) == 1 and len(r[0]) > 60 and "Take It" not in r[0]]
            rec["blurb"] = single[0] if single else None
        if any(r and r[0] == "Annual Fee" for r in rs) and not rec["spec"]:
            for r in rs:
                for i in range(0, len(r) - 1, 2):
                    if r[i]:
                        rec["spec"][r[i]] = r[i + 1]
    reviews.append(rec)
(DATA / "milelion_reviews.json").write_text(json.dumps(reviews, indent=1, ensure_ascii=False))

# Strategy post: tables whose header row starts with "Card", grouped by section heading
c = json.loads((RAW / "milelion" / "strategy_2026.json").read_text())[0]["content"]["rendered"]
parts = re.split(r"<h([23])[^>]*>(.*?)</h\1>", c, flags=re.S)
sections = {}
for i in range(1, len(parts), 3):
    rows = []
    for t in re.findall(r"<table.*?</table>", parts[i + 2], re.S):
        rs = table_rows(t)
        if rs and rs[0][:1] == ["Card"]:
            # drop sign-up links and referral codes that ride along in the card cell
            rows += [re.sub(r"\s*(Apply( via app with (referral )?code \w+)?|Review)\b", "", r[0]).strip() for r in rs[1:] if r]
    if rows:
        sections[clean(parts[i + 1])] = rows
(DATA / "milelion_strategy_2026.json").write_text(json.dumps(sections, indent=1, ensure_ascii=False))
print(len(reviews), "reviews;", len(sections), "strategy sections")
