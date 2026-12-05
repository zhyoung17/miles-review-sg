"""Build seedly_ratings.json from the saved Seedly API downloads.

Usage: python3 scripts/build_seedly.py   (reads raw/seedly/, writes data/seedly_ratings.json)
"""
import collections
import glob
import json
import os
import statistics
import sys
from common import RAW, DATA

RECENT_CUTOFF = "2024-12-05"  # reviews in the 24 months to the 5 Dec 2026 snapshot

# (card as asked, Seedly product id, type, note)
MAP = [
    ("American Express Platinum Charge", 751, "miles",
     "Seedly page 'AMEX Platinum Card' (0.78 mpd, reviews cite S$1,200 credits) = the Platinum Charge card; name is ambiguous on Seedly"),
    ("American Express Platinum Credit Card", 236, "miles", None),
    ("AMEX KrisFlyer Ascend", 80, "miles", None),
    ("AMEX KrisFlyer Credit Card", 52, "miles", None),
    ("AMEX PPS", 321, "miles",
     "Seedly titles this 'AMEX Singapore Airlines Solitaire PPS Credit Card' but its plan is the PPS Club card; no reviews"),
    ("AMEX Solitaire PPS", 322, "miles", None),
    ("BOC Elite Miles World Mastercard", 243, "miles", None),
    ("Citi PremierMiles", 53, "miles",
     "Visa page; page also lists a Citi Rewards plan but no review is tagged to it"),
    ("Citi PremierMiles", 712, "miles", "Mastercard page"),
    ("Citi Prestige", 303, "miles", None),
    ("Citi Rewards", 79, "miles", None),
    ("DBS Altitude (Visa and AMEX)", 54, "miles", "Visa page"),
    ("DBS Altitude (Visa and AMEX)", 289, "miles", "AMEX page"),
    ("DBS Vantage", 719, "miles", None),
    ("DBS Woman's World Card", 76, "miles", None),
    ("DBS yuu Card", 732, "miles", "Visa page"),
    ("DBS yuu Card", 733, "miles", "AMEX page"),
    ("HSBC Premier Mastercard", 305, "miles", None),
    ("HSBC Revolution", 75, "miles", None),
    ("HSBC TravelOne", 749, "miles", None),
    ("KrisFlyer UOB Credit Card", 237, "miles", None),
    ("Maybank Horizon Visa Signature", 233, "miles", None),
    ("Maybank Visa Infinite", 312, "miles", "no reviews"),
    ("Maybank World Mastercard", 251, "miles", None),
    ("OCBC 90°N (Visa/MC)", 227, "miles", "Mastercard page"),
    ("OCBC 90°N (Visa/MC)", 720, "miles", "Visa page; no reviews"),
    ("OCBC Rewards (formerly OCBC Titanium Rewards)", 77, "miles", None),
    ("OCBC VOYAGE", 293, "miles", None),
    ("Standard Chartered Journey", 755, "miles", None),
    ("Standard Chartered Smart", 728, "miles", None),
    ("Standard Chartered Visa Infinite", 235, "miles", None),
    ("Trust Freedom (Trust Link successor)", 724, "miles",
     "No Trust Freedom page; one shared 'Trust Bank' page covers Trust/NTUC Link and Trust Cashback (see plan_breakdown)"),
    ("UOB Lady's / Lady's Solitaire", 246, "miles", "Lady's Card page"),
    ("UOB Lady's / Lady's Solitaire", 741, "miles", "Lady's Solitaire page"),
    ("UOB Preferred Platinum Visa (PPV)", 74, "miles", None),
    ("UOB PRVI Miles", 51, "miles", "Visa page"),
    ("UOB PRVI Miles", 604, "miles", "Mastercard page"),
    ("UOB PRVI Miles", 605, "miles", "AMEX page; no reviews"),
    ("UOB Visa Infinite Metal", 742, "miles", "no reviews"),
    ("UOB Visa Signature", 295, "miles", None),
    # cashback
    ("UOB One", 57, "cashback", None),
    ("UOB Absolute Cashback", 629, "cashback", None),
    ("Citi Cash Back+", 398, "cashback", None),
    ("OCBC 365", 60, "cashback", None),
    ("OCBC Infinity Cashback", 766, "cashback", None),
    ("DBS Live Fresh", 64, "cashback", None),
    ("Trust Cashback / Freedom cashback mode", 724, "cashback",
     "Shared 'Trust Bank' page (Link + Cashback); see plan_breakdown for the Cashback-only split"),
    ("Maybank Family & Friends", 252, "cashback", None),
    ("SC Simply Cash", 66, "cashback",
     "Page also hosts 13 reviews of the SC Rewards+ plan (avg 3.15); Simply Cash-tagged reviews avg 4.2"),
    ("AMEX True Cashback", 67, "cashback", None),
    ("HSBC Live+", 773, "cashback", None),
]


MISSING = [
    "AMEX HighFlyer", "Chocolate Visa Card", "Citi ULTIMA", "DBS Chromo", "DBS Insignia",
    "DCS Imperium", "Maybank XL Rewards", "OCBC Premier Visa Infinite",
    "Standard Chartered Beyond", "UOB Reserve",
]


def main():
    raw, out = str(RAW / "seedly"), str(DATA / "seedly_ratings.json")
    prods = {p["id"]: p for p in json.load(open(os.path.join(raw, "api_items_per200.json")))["data"]}
    rows = []
    for card, pid, typ, note in MAP:
        p = prods[pid]
        revs = []
        for f in sorted(glob.glob(os.path.join(raw, "reviews", f"reviews_{pid}_p*.json"))):
            revs += json.load(open(f))["data"]
        assert len(revs) == p["reviewsCount"], (pid, len(revs), p["reviewsCount"])
        dates = sorted(r["createdAt"][:10] for r in revs)
        recent = [r["rating"] for r in revs if r["createdAt"][:10] >= RECENT_CUTOFF]
        row = {
            "card": card,
            "seedly_name": p["name"].strip(),
            "rating": p["rating"] if p["reviewsCount"] else None,
            "review_count": p["reviewsCount"],
            "latest_review_date": dates[-1] if dates else None,
            "url": f"https://seedly.sg/reviews/credit-cards/{p['slug']}/",
            "type": typ,
            "oldest_review_date": dates[0] if dates else None,
            "reviews_last_24m": len(recent),
            "rating_last_24m": round(statistics.mean(recent), 2) if recent else None,
            "computed_mean_all": round(statistics.mean(r["rating"] for r in revs), 2) if revs else None,
        }
        plans = collections.defaultdict(list)
        for r in revs:
            plans[r.get("planName") or "(untagged)"].append(r["rating"])
        if len([k for k in plans if k != "(untagged)"]) > 1:
            row["plan_breakdown"] = {k: {"count": len(v), "avg": round(statistics.mean(v), 2)}
                                     for k, v in plans.items()}
        if note:
            row["note"] = note
        rows.append(row)
    for card in MISSING:
        rows.append({
            "card": card, "seedly_name": None, "rating": None, "review_count": 0,
            "latest_review_date": None, "url": None, "type": "miles",
            "note": "No Seedly page: not in the full credit-cards listing (127 cards) or Seedly's review sitemap",
        })
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(rows, open(out, "w"), indent=1, ensure_ascii=False)
    for r in [x for x in rows if x["url"]]:
        print(f"{r['type'][:4]} | {r['card'][:38]:38} | {r['seedly_name'][:45]:45} | {r['rating']} | {r['review_count']} | {r['latest_review_date']} | 24m:{r['reviews_last_24m']} {r['rating_last_24m']} | mean {r['computed_mean_all']}")


if __name__ == "__main__":
    main()
