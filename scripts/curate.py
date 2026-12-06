"""Hand-curated layer on top of the scraped MileLion data: segment, bonus summary, cap and
minimum spend for each card. Every value was read from that card's MileLion review or the
2026 strategy post (snapshot 5 Dec 2026); bonus, cap and minimum-spend lines were corrected on
6 Dec 2026 against data/earn_rules.json (the banks' own terms where checked). Writes data/cards_curated.json."""
import json
from common import DATA

ml = {r["slug"]: r for r in json.loads((DATA / "milelion_reviews.json").read_text())}
strategy = json.loads((DATA / "milelion_strategy_2026.json").read_text())
OWN = "What cards am I using for 2026?"   # the section listing MileLion's own lineup
# "Minipack for smaller spenders" table in the strategy post (its header row isn't a Card table)
MINIPACK = {"citi-rewards", "dbs-wwmc", "uob-ppv", "uob-vs"}

# id, MileLion review slug, short name, issuer, segment, bonus, cap, minimum spend
C = [
# id, slug, short name, issuer, segment, bonus line, cap line, min-spend line
("citi-rewards","review-citi-rewards-credit-card","Citi Rewards","Citi","specialist","4 mpd online (not travel or mobile wallet) and at department, clothing, shoe and bag stores; Amaze route suspended from 3 Dec 2026","S$1,000 / statement month","None"),
("dbs-wwmc","review-dbs-womans-world-card","DBS Woman's World","DBS","specialist","4 mpd on online spend, SGD or FCY","S$1,000 / calendar month","None"),
("uob-ppv","review-uob-preferred-platinum-visa-card","UOB Preferred Visa","UOB","specialist","4 mpd mobile contactless + selected online MCCs","S$600 + S$600 / calendar month","None (S$5 blocks)"),
("uob-vs","review-uob-visa-signature-card","UOB Visa Signature","UOB","specialist","4 mpd contactless & petrol (SGD) + all FCY","S$1,200 + S$1,200 / statement month","S$1,000 per bucket"),
("hsbc-rev","review-hsbc-revolution-card","HSBC Revolution","HSBC","specialist","4 mpd dining, shopping, taxis & ride-hailing, travel (online/contactless; SimplyGo doesn't count)","S$1,000 / calendar month (S$1,200 at 8 mpd with S$50k in EGA)","None"),
("maybank-xl","review-maybank-xl-rewards-card","Maybank XL Rewards","Maybank","specialist","4 mpd dining, shopping, travel, entertainment + all FCY","S$1,000 / calendar month","S$500 / calendar month"),
("uob-ladys","review-uob-ladys-card-ladys-solitaire","UOB Lady's / Solitaire","UOB","specialist","4 mpd on 1 (Lady's) or 2 (Solitaire) chosen categories","S$1,000 (Lady's); S$1,500 split S$750 per category (Solitaire)","None"),
("ocbc-rewards","review-ocbc-titanium-rewards-card","OCBC Rewards","OCBC","specialist","4 mpd shopping online & offline; 6 mpd Shopee/Lazada/Taobao/TikTok Shop/Watsons to 31 Mar 2027","S$1,110 / calendar month (6 mpd spend uses it too)","None"),
("dbs-yuu","review-dbs-yuu-card","DBS yuu","DBS","specialist","10 mpd at yuu merchants (Cold Storage, Giant, foodpanda...) & SimplyGo; 2.78 mpd without the min spend","S$823 / calendar month","S$800 any spend, plus 4 different yuu merchants"),
("maybank-world","review-maybank-world-mastercard","Maybank World Mastercard","Maybank","specialist","4 mpd petrol and selected retail & dining (in person, no min spend); 2.8 to 3.2 mpd FCY","Uncapped (Luxury Galleria S$5,000 / month)","S$800 for 2.8 mpd FCY; S$4,000 for 3.2 mpd"),
("maybank-horizon","review-maybank-horizon-visa-signature-card","Maybank Horizon","Maybank","specialist","2.8 mpd air tickets and FCY; 3.2 mpd on 8 Asian currencies to 31 Jan 2027; 1.2 mpd local retail","SGD air tickets S$10,000 / calendar month","S$800 / calendar month for 2.8 mpd"),
("sc-smart","review-standard-chartered-smart-card","StanChart Smart","StanChart","specialist","Up to 9.28 mpd fast food, streaming, SimplyGo; EV charging to 31 Dec 2026 (applications suspended Oct 2026)","Uncapped","S$800 (7.42 mpd) / S$1,500 (9.28 mpd) per statement month"),
("krisflyer-uob","review-krisflyer-uob-credit-card","KrisFlyer UOB","UOB","general","3 mpd SIA, Scoot, KrisShop, Kris+, Pelago; 2.4 mpd dining, online, travel, transport","Uncapped","S$1,000 SIA Group spend a year unlocks 2.4 mpd"),
("trust-freedom","review-trust-freedom-card","Trust Freedom","Trust","general","1.3 mpd everywhere, zero FCY fee, no annual fee","Uncapped","None"),
("boc-elite","review-boc-elite-miles-world-mastercard","BOC Elite Miles","BOC","general","1.4 mpd local, 2.8 mpd FCY","Uncapped","None"),
("hsbc-travelone","review-hsbc-travelone-card","HSBC TravelOne","HSBC","general","1.2 mpd local, 2.4 mpd FCY","Uncapped","None"),
("sc-journey","review-standard-chartered-journey-card","StanChart Journey","StanChart","general","1.2 mpd local, 2 mpd FCY; 3 mpd on online SGD groceries, food delivery, transport","S$1,000 / statement month on the 3 mpd","None"),
("uob-prvi","review-uob-prvi-miles-card","UOB PRVI Miles","UOB","general","1.4 mpd local, 2.4 mpd FCY; up to 8 mpd Agoda/Expedia","Uncapped","None"),
("citi-pm","review-citi-premiermiles-card","Citi PremierMiles","Citi","general","1.2 mpd local, 2.2 mpd FCY; 6.2 to 7.2 mpd Agoda, 10 mpd Kaligo (bookings to 31 Dec 2026)","Uncapped","None"),
("dbs-altitude","review-dbs-altitude-card","DBS Altitude","DBS","general","1.3 mpd local, 2.2 mpd FCY","Uncapped","None"),
("ocbc-90n","review-ocbc-90n-card","OCBC 90°N","OCBC","general","1.3 mpd local, 2.1 mpd FCY (Agoda bonus ended 10 Oct 2026)","Uncapped","None"),
("chocolate","review-chocolate-visa-card","Chocolate Visa","Chocolate","general","1 mpd (Max Miles) on first S$2,000, then 0.4; no FCY fee; miles on bills","S$2,000 / calendar month at 1 mpd","S$5,000 ADB to earn Max Miles"),
("amex-kf","review-amex-krisflyer-credit-card","AMEX KrisFlyer","AMEX","general","1.3 mpd; 2 mpd SIA, Scoot, KrisShop, Pelago, Grab","Grab bonus capped at S$200 / calendar month","None"),
("amex-kf-ascend","review-amex-krisflyer-ascend","AMEX KrisFlyer Ascend","AMEX","general","1.5 mpd; 2 mpd SIA, Scoot, KrisShop, Pelago, Grab","Grab bonus capped at S$200 / calendar month","None"),
("amex-highflyer","review-amex-highflyer-card","AMEX HighFlyer","AMEX","general","1.2 mpd; 2 mpd SIA Group (business card)","Uncapped","None"),
("dbs-chromo","review-dbs-chromo-card","DBS Chromo","DBS","general","1.3 mpd SGD only; no FCY earn (better as cashback)","Uncapped","None"),
("amex-plat-credit","review-american-express-platinum-credit-card","AMEX Platinum Credit","AMEX","general","0.57 mpd; 2.84 mpd at 10Xcelerator merchants","Uncapped","None"),
("hsbc-premier","review-hsbc-premier-mastercard","HSBC Premier MC","HSBC","general","1.68 mpd local, 2.76 mpd FCY (HSBC Premier clients)","Uncapped","HSBC Premier relationship"),
("ocbc-premier-vi","review-ocbc-premier-visa-infinite","OCBC Premier VI","OCBC","general","1.28 mpd local, 2.24 mpd FCY (OCBC Premier clients)","Uncapped","OCBC Premier relationship"),
("amex-pps","review-amex-pps-credit-card","AMEX PPS","AMEX","general","1.5 mpd from 1 Nov 2026; 2 mpd on FCY above S$3,800 a month and on SIA Group (PPS Club members only)","Uncapped","PPS Club membership"),
("amex-sol-pps","review-amex-solitaire-pps-credit-card","AMEX Solitaire PPS","AMEX","general","1.5 mpd from 1 Nov 2026; 2.4 mpd on FCY above S$3,800 a month; 2 mpd SIA Group (Solitaire PPS only)","Uncapped","Solitaire PPS membership"),
("dbs-vantage","review-dbs-vantage-card","DBS Vantage","DBS","premium","1.4 mpd local, 2.2 mpd FCY; 25k miles with fee; 10 lounge visits","Uncapped","None"),
("citi-prestige","review-citi-prestige-card","Citi Prestige","Citi","premium","1.3 mpd local, 2 mpd FCY","Uncapped","None"),
("ocbc-voyage","review-ocbc-voyage-card","OCBC VOYAGE","OCBC","premium","1.3 mpd local, 2.2 mpd FCY","Uncapped","None"),
("sc-vi","review-standard-chartered-visa-infinite-card","StanChart Visa Infinite","StanChart","premium","Up to 1.4 mpd local, up to 3 mpd FCY","Uncapped","S$2,000 / statement month for top rates"),
("sc-beyond","review-standard-chartered-beyond-card","StanChart Beyond","StanChart","premium","1.5 mpd local, 3 mpd FCY; 2 mpd local and 3.5 to 4 mpd FCY for Priority Banking / Private clients","Uncapped","None (higher tiers by banking status)"),
("uob-vi-metal","review-uob-visa-infinite-metal-card","UOB Visa Infinite Metal","UOB","premium","1.4 mpd local, 2.4 mpd FCY","Uncapped","None"),
("maybank-vi","review-maybank-visa-infinite-card","Maybank Visa Infinite","Maybank","premium","1.2 mpd local, 2 mpd FCY (3.2 mpd with S$4,000 a month)","Uncapped","S$4,000 / calendar month for 3.2 mpd FCY"),
("amex-plat-charge","review-american-express-platinum-charge","AMEX Platinum Charge","AMEX","premium","0.63 mpd local and FCY; 2.2 mpd FCY if enrolled (to 22 Feb 2027); 3.1 to 6.25 mpd at 10Xcelerator","FCY promo S$15,000; 6.25 mpd on the first S$16,000 a year","None"),
("dcs-imperium","review-dcs-imperium-card","DCS Imperium","DCS","premium","1.6 mpd local, up to 4 mpd FCY (invite only)","Uncapped","S$4,000 FCY / calendar month for 4 mpd"),
("citi-ultima","review-citi-ultima-credit-card","Citi ULTIMA","Citi","ultra","1.6 mpd local, 2 mpd FCY; 150k miles with fee","Uncapped","None"),
("dbs-insignia","review-dbs-insignia-credit-card","DBS Insignia","DBS","ultra","1.6 mpd local, 2 mpd FCY; 100k miles with fee","Uncapped","None"),
("uob-reserve","review-uob-reserve-visa-infinite","UOB Reserve","UOB","ultra","1.6 mpd local, 2.4 mpd FCY; 2 mpd at luxury boutiques; 100k miles with fee","Luxury bonus S$20,000 / calendar month","None"),
]
ALIAS = {"citi-rewards": "Citi Rewards", "dbs-wwmc": "DBS Woman", "uob-ppv": "UOB Preferred", "uob-vs": "UOB Visa Signature",
         "hsbc-rev": "HSBC Revolution", "maybank-xl": "Maybank XL", "uob-ladys": "UOB Lady", "ocbc-rewards": "OCBC Rewards",
         "dbs-yuu": "DBS yuu", "maybank-world": "Maybank World", "maybank-horizon": "Maybank Horizon",
         "krisflyer-uob": "KrisFlyer UOB", "trust-freedom": "Trust Freedom"}
out = []
for cid, slug, name, issuer, seg, bonus, cap, mins in C:
    r = ml[slug]; s = r["spec"]; a = ALIAS.get(cid)
    picks = sorted(h for h, rows in strategy.items() if h != OWN and a and any(a in x for x in rows))
    out.append(dict(id=cid, name=name, issuer=issuer, segment=seg, bonus=bonus, cap=cap, min_spend=mins,
        income=s.get("Income Req.") or s.get("Min. Income"), annual_fee=s.get("Annual Fee"), fcy_fee=s.get("FCY Fee"),
        local_mpd=s.get("Local Earn"), fcy_mpd=s.get("FCY Earn"), transfer_partners=s.get("Transfer Partners"),
        ml_verdict=r.get("verdict"), ml_verdict_recurring=r.get("verdict_recurring"), ml_blurb=r.get("blurb"),
        ml_url=r["url"], ml_date=r["date"],
        ml_wallet_2026=bool(a) and any(a in x for x in strategy.get(OWN, [])),
        minipack=cid in MINIPACK, ml_category_picks=picks))
(DATA / "cards_curated.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(len(out), "cards;", sum(c["ml_wallet_2026"] for c in out), "in MileLion's 2026 lineup")
