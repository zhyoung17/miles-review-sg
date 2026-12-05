#!/usr/bin/env python3
"""Build data/tim_tiers.json: the tier or 1-10 rating Tim Talks Money (TikTok @timtalksmoneysg) gives each card.
Read by hand off the auto-captions that fetch_tiktok.py saves to raw/tiktok/transcripts.json (5 Dec 2026).
The captions are machine-made and mangle names ("City Rewards", "Chris Flyer"), so each row was matched to a card
by reading the passage, and quotes are short stretches the captions got right.
kind: tier (S A B C D), rating (1-10), blind (position in his blind top-10; kept as evidence, not scored)."""
import json
from common import DATA
V = "https://www.tiktok.com/@timtalksmoneysg/video/"
ONLINE, BLIND, PART2, PART1, RATE2, RATE1, AMEX = ("7703056670804446482", "2026-11-01"), ("7652941005263539474", "2026-06-19"), \
    ("7628917202149723399", "2026-04-15"), ("7619266288032025864", "2026-03-20"), ("7592185114138922247", "2026-01-06"), \
    ("7568429316996861192", "2025-11-03"), ("7567595554868432136", "2025-11-01")
rows = []
def add(card, vid, kind, value, quote="", note=""):
    rows.append(dict(card=card, url=V + vid[0], date=vid[1], kind=kind, value=value, quote=quote, note=note))

add("citi-rewards", ONLINE, "tier", "A", "a top notch miles card that gets you 4 miles per dollar for nearly all online spending", "online-spending ranking")
add("citi-rewards", PART2, "tier", "A", "the only reason it doesn't make the S tier for me is that the travel related exclusion is a big one")
add("citi-rewards", RATE1, "rating", 8, "a relatively versatile miles card")
add("citi-rewards", BLIND, "blind", 3)
add("uob-ppv", ONLINE, "tier", "B", "an overlooked card for online spend", "online-spending ranking")
add("uob-ppv", PART1, "tier", "A", "a solid four mile per dollar option for mobile contactless payments")
add("uob-ppv", BLIND, "blind", 4)
add("dbs-wwmc", ONLINE, "tier", "S", "this is really the all weather online spending card", "online-spending ranking")
add("dbs-wwmc", PART1, "tier", "S", "it's really the go to all weather online spending card for 4 miles per dollar")
add("dbs-wwmc", RATE2, "rating", 9, "It's hands down the best 4 miles per dollar online spending card out there.")
add("dbs-wwmc", BLIND, "blind", 2)
add("hsbc-rev", ONLINE, "tier", "A", "This is a solid card that covers most everyday spend.", "online-spending ranking")
add("hsbc-rev", BLIND, "blind", 5)
add("dbs-altitude", PART2, "tier", "C", "it has a slightly lower earn rate than other no annual fee general spending cards")
add("dbs-altitude", RATE1, "rating", 4, "it does a job and you'll get a decent amount of miles")
add("dbs-altitude", BLIND, "blind", 8)
add("maybank-xl", PART2, "tier", "A", "it does come with a minimum spend of $500")
add("ocbc-rewards", PART2, "tier", "B", "I'd probably rate this higher if there was a wider range of use cases for it beyond just shopping and vouchers")
add("ocbc-rewards", BLIND, "blind", 7)
add("uob-prvi", PART1, "tier", "B", "the best no annual fee general spending card when you can't lock in those 4 miles per dollar")
add("amex-kf", PART1, "tier", "D", "it's one of those super heavily marketed cards", "he names the Ascend's 1.2 mpd in the same breath; the tier is scored for the entry card only")
add("amex-kf", AMEX, "tier", "D", "this is really a credit card that no one who is serious about earning miles should be getting")
add("amex-kf", RATE1, "rating", 1, "one of the worst miles cards out there")
add("amex-kf", BLIND, "blind", 10)
add("krisflyer-uob", PART1, "tier", "B", "this gives you an uncapped 3 miles per dollar on all those transactions")
add("krisflyer-uob", BLIND, "blind", 6)
add("uob-ladys", RATE2, "rating", 7, "It's a great specialized spending card that gives you four miles per dollar on specific categories of spend.")
add("citi-pm", RATE2, "rating", 3, "it's a general spending card and not a very good one at that")
add("citi-pm", BLIND, "blind", 9)
add("hsbc-travelone", RATE2, "rating", 3, "If you wanna earn", "he says it is not the card for KrisFlyer miles; the caption garbles the rest")
add("uob-vs", RATE1, "rating", 10, "then this really is a must have")
add("uob-vs", BLIND, "blind", 1)

(DATA / "tim_tiers.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
print(len(rows), "rows,", len({r["card"] for r in rows}), "cards ->", DATA / "tim_tiers.json")
