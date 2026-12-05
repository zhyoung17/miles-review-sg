#!/usr/bin/env python3
"""Fetch Tim Talks Money's card-ranking videos from TikTok: the video list, then each video's auto-captions.
Needs yt-dlp (pip install yt-dlp). Writes raw/tiktok/list.json, raw/tiktok/<id>.vtt and raw/tiktok/transcripts.json
(all git-ignored: the transcripts are his words). The tiers are then read off the transcripts by hand into
tim_tiers.py, because the captions are machine-made and mangle card names.
Usage: python3 fetch_tiktok.py [--all-cards]   (--all-cards also fetches single-card videos from the last 18 months)"""
import json, re, subprocess, sys, time
from datetime import datetime, timezone, timedelta
from common import RAW

ACCOUNT = "https://www.tiktok.com/@timtalksmoneysg"
OUT = RAW / "tiktok"
RANKING = re.compile(r"\b(rank|rate|rating|ranking)\b", re.I)
MILES = re.compile(r"air miles credit card|miles card", re.I)
CARD = re.compile(r"credit ?card|miles card|\bmpd\b|miles[- ]per[- ]dollar", re.I)

def listing():
    f = OUT / "list.json"
    if not f.exists():
        r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", ACCOUNT], capture_output=True, text=True, timeout=600)
        if r.returncode: sys.exit("yt-dlp could not list the account:\n" + r.stderr[-800:])
        f.write_text(r.stdout)
    return json.loads(f.read_text())["entries"]

def vtt_text(vtt):
    lines = [l.strip() for l in vtt.splitlines() if l.strip() and "-->" not in l and not l.startswith("WEBVTT") and not l.strip().isdigit()]
    return " ".join(lines)

def captions(vid):
    got = sorted(OUT.glob(vid + "*.vtt"))
    if not got:
        subprocess.run(["yt-dlp", "--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", "eng.*,en.*",
                        "-o", str(OUT / "%(id)s"), f"{ACCOUNT}/video/{vid}"], capture_output=True, text=True, timeout=180)
        time.sleep(2)
        got = sorted(OUT.glob(vid + "*.vtt"))
    return vtt_text(got[0].read_text()) if got else None

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    since = datetime.now(timezone.utc) - timedelta(days=548)
    rows = []
    for v in listing():
        cap = v.get("description") or v.get("title") or ""
        when = datetime.fromtimestamp(v["timestamp"], timezone.utc)
        ranking = bool(RANKING.search(cap) and MILES.search(cap) and "cashback" not in cap.lower())
        single = "--all-cards" in sys.argv and when >= since and bool(CARD.search(cap))
        if not (ranking or single): continue
        rows.append({"id": v["id"], "date": when.strftime("%Y-%m-%d"), "url": f"{ACCOUNT}/video/{v['id']}", "kind": "ranking" if ranking else "card",
                     "views": v.get("view_count"), "caption": cap, "transcript": captions(v["id"])})
        print(rows[-1]["date"], rows[-1]["kind"], "captions" if rows[-1]["transcript"] else "NO CAPTIONS", cap.replace("\n", " ")[:70])
    (OUT / "transcripts.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    print(len(rows), "videos;", sum(1 for r in rows if r["transcript"]), "with captions ->", OUT / "transcripts.json")

if __name__ == "__main__":
    main()
