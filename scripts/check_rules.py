#!/usr/bin/env python3
"""Check data/earn_rules.json, the hand-researched earn rules behind the card-combo feature.

    python3 check_rules.py                      # validate every record; exit 1 on any error
    python3 check_rules.py --combo ID ID ...    # best card in a wallet for each kind of spend
    python3 check_rules.py --milelion           # MileLion's own 2026 wallet vs his category picks
    add --requires to count rules gated by a balance, banking tier or sign-up (skipped by default)

The combo view is a rough check of the data, not the feature: it flags minimum spends and
chosen categories (UOB Lady's) rather than modelling them, and ignores how caps fill.
The page's own engine is scripts/wallet.js, tested by scripts/test_wallet.js."""
import json, sys
from common import DATA

RULES = DATA / "earn_rules.json"
CATS = {"dining", "food_delivery", "groceries", "shopping", "transport", "ride_hailing", "petrol",
        "travel", "entertainment", "health_beauty", "bills", "all"}
CURRENCY = {"any", "sgd", "fcy"}
CHANNEL = {"any", "online", "contactless", "mobile_contactless", "online_or_contactless", "in_person"}
PERIOD = {"calendar_month", "statement_month", "calendar_quarter", "calendar_year", "membership_year", "promo"}
TOP = ["id", "name", "status", "eligibility", "points_currency", "earn_block", "base", "fcy_fee_pct", "rules", "choose",
       "no_earn", "no_earn_categories", "watch_out", "after_cap", "points", "sources", "verified", "changes_since_review", "open_questions"]
RULE = ["label", "categories", "excludes_categories", "merchants", "mpd", "currency", "channel", "cap",
        "min_spend", "requires", "variant", "choice", "active", "valid_until", "conditions", "excludes"]


def validate(recs):
    errs = []
    curated = {c["id"] for c in json.loads((DATA / "cards_curated.json").read_text())}
    ids = [r.get("id") for r in recs]
    for missing in sorted(curated - set(ids)):
        errs.append(f"{missing}: no record")
    for extra in sorted(set(ids) - curated):
        errs.append(f"{extra}: not a card in cards_curated.json")
    if len(ids) != len(set(ids)):
        errs.append("duplicate ids")
    buckets = {}
    for r in recs:
        cid = r.get("id", "?")
        e = lambda m: errs.append(f"{cid}: {m}")
        for k in TOP:
            if k not in r:
                e(f"missing field {k}")
        if r.get("status") not in ("open", "closed"):
            e("status must be open or closed")
        if r.get("verified") not in ("bank", "review_only"):
            e("verified must be bank or review_only")
        base = r.get("base") or {}
        for k in ("local_mpd", "fcy_mpd"):
            if not isinstance(base.get(k), (int, float, type(None))):
                e(f"base.{k} must be a number or null")
        for s in r.get("sources") or []:
            if s.get("type") not in ("bank", "review", "news") or not s.get("url"):
                e(f"bad source {s}")
        if not set(r.get("no_earn_categories") or []) <= CATS - {"all"}:
            e("no_earn_categories outside the category list")
        ch = r.get("choose")
        if ch and not set(ch.get("options", [])) <= CATS:
            e(f"choose.options outside the category list: {set(ch['options']) - CATS}")
        for i, rule in enumerate(r.get("rules") or []):
            re_ = lambda m: e(f"rule {i + 1} ({rule.get('label', '')[:40]}): {m}")
            for k in RULE:
                if k not in rule:
                    re_(f"missing field {k}")
            cats = set(rule.get("categories") or []) | set(rule.get("excludes_categories") or [])
            if not cats <= CATS:
                re_(f"unknown categories {cats - CATS}")
            if not rule.get("categories") and not rule.get("merchants"):
                re_("needs categories or merchants")
            if not isinstance(rule.get("mpd"), (int, float)) or rule["mpd"] <= 0:
                re_("mpd must be a positive number")
            if rule.get("currency") not in CURRENCY:
                re_(f"currency {rule.get('currency')!r}")
            if rule.get("channel") not in CHANNEL:
                re_(f"channel {rule.get('channel')!r}")
            cap = rule.get("cap")
            if cap is not None:
                if cap.get("period") not in PERIOD:
                    re_(f"cap period {cap.get('period')!r}")
                if not isinstance(cap.get("spend"), (int, float, type(None))):
                    re_("cap.spend must be a number or null")
                if not cap.get("bucket"):
                    re_("cap needs a bucket")
                else:
                    seen = buckets.setdefault(cap["bucket"], (cid, cap.get("spend"), cap.get("period")))
                    if seen != (cid, cap.get("spend"), cap.get("period")):
                        re_(f"bucket {cap['bucket']} differs from another rule using it: {seen}")
            for k in ("requires", "variant", "choice"):
                if not isinstance(rule.get(k), (str, type(None))):
                    re_(f"{k} must be text or null")
            ms = rule.get("min_spend")
            if ms is not None and (ms.get("period") not in PERIOD | {None} or
                                   not isinstance(ms.get("amount"), (int, float, type(None)))):
                re_("min_spend needs a numeric amount and a known period")
    return errs


# ---------- rough combo view ----------
PAY = {  # way to pay -> (channels that accept it, currency)
    "tap": ({"any", "contactless", "mobile_contactless", "online_or_contactless", "in_person"}, "sgd"),
    "online": ({"any", "online", "online_or_contactless"}, "sgd"),
    "overseas": ({"any", "contactless", "mobile_contactless", "online_or_contactless", "in_person"}, "fcy"),
}
SHOW = ["dining", "food_delivery", "groceries", "shopping", "transport", "ride_hailing", "petrol", "travel",
        "entertainment", "health_beauty", "bills"]


def best(recs, cat, pay, gated=False):
    chans, cur = PAY[pay]
    opts = []
    for r in recs:
        mine = []  # a card's matching rules replace its base rate, even a lower one (e.g. bills on Maybank Horizon)
        no_earn = cat in r["no_earn_categories"]  # only a rule naming the category earns there
        for rule in r["rules"]:
            covers = cat in rule["categories"] or (not no_earn and "all" in rule["categories"]
                                                   and cat not in rule["excludes_categories"])
            if (rule["active"] and covers and rule["channel"] in chans and rule["currency"] in ("any", cur)
                    and (gated or not rule["requires"]) and rule["variant"] in (None, "Solitaire")):
                note = []
                if rule["choice"]:
                    note.append("if chosen")
                if rule["requires"]:
                    note.append("needs " + rule["requires"][:30])
                if rule["merchants"]:
                    note.append("named merchants")
                if rule["cap"] and rule["cap"].get("spend"):
                    note.append(f"cap S${rule['cap']['spend']:,.0f}")
                if rule["min_spend"]:
                    note.append("min spend")
                if rule["valid_until"]:
                    note.append("to " + rule["valid_until"])
                # ties go to the rule with fewer strings attached
                mine.append(((rule["mpd"], not rule["min_spend"], not rule["choice"], not rule["merchants"],
                              (rule["cap"] or {}).get("spend") or 1e9), r["name"], ", ".join(note)))
        b = r["base"]["fcy_mpd" if cur == "fcy" else "local_mpd"]
        if mine:
            opts.append(max(mine))
        elif b and not no_earn:
            opts.append(((b, True, True, True, 1e9), r["name"], "base"))
    if not opts:
        return None
    key, name, note = max(opts)
    return key[0], name, note


def combo(recs, ids, gated=False):
    pick = [r for r in recs if r["id"] in ids]
    unknown = set(ids) - {r["id"] for r in pick}
    if unknown:
        sys.exit(f"unknown ids: {', '.join(sorted(unknown))}")
    print(f"{'spend':14s} | {'tap in SG':34s} | {'online in SGD':34s} | overseas")
    for cat in SHOW:
        cells = []
        for pay in PAY:
            b = best(pick, cat, pay, gated)
            cells.append(f"{b[1]} {b[0]:g}" + (f" ({b[2]})" if b[2] else "") if b else "-")
        print(f"{cat:14s} | {cells[0]:34s} | {cells[1]:34s} | {cells[2]}")


MILELION_WALLET = ["citi-rewards", "dbs-wwmc", "dbs-yuu", "hsbc-rev", "krisflyer-uob", "maybank-horizon",
                   "maybank-world", "maybank-xl", "ocbc-rewards", "uob-ladys", "uob-ppv", "uob-vs"]

if __name__ == "__main__":
    recs = json.loads(RULES.read_text())
    errs = validate(recs)
    if "--combo" in sys.argv or "--milelion" in sys.argv:
        ids = MILELION_WALLET if "--milelion" in sys.argv else [
            a for a in sys.argv[sys.argv.index("--combo") + 1:] if not a.startswith("--")]
        combo(recs, ids, "--requires" in sys.argv)
        if "--milelion" in sys.argv:
            print("\nMileLion's own picks (data/milelion_strategy_2026.json):")
            for k, v in json.loads((DATA / "milelion_strategy_2026.json").read_text()).items():
                if not k.startswith("What cards"):
                    print(f"  {k}: {', '.join(v)}")
    print(f"\n{len(recs)} cards, {sum(len(r['rules']) for r in recs)} bonus rules, "
          f"{sum(r['verified'] == 'bank' for r in recs)} checked on the issuer's own terms; {len(errs)} errors")
    for x in errs:
        print("  ", x)
    sys.exit(1 if errs else 0)
