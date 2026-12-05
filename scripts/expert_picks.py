#!/usr/bin/env python3
"""Build data/expert_picks.json from rows extracted by hand from each article on 5 Dec 2026.
Mainly Miles blocks scripts, so its rows were read in a browser-like text reader, not scraped.
Reason strings: site's own words in single quotes; 'N/5' prefix = the site's own score."""
import json

from common import DATA
OUT = DATA / "expert_picks.json"
rows = []

def add(art, card, use_case, rank, sentiment, reason):
    site, title, url, date = art
    assert sentiment in ("recommend", "neutral", "avoid")
    rows.append(dict(site=site, article_title=title, article_url=url, article_date=date,
                     card=card, use_case=use_case, rank=rank, sentiment=sentiment, reason=reason))

# ---------------- Suitesmile ----------------
SS_BEST = ("Suitesmile", "Best Miles Credit Cards in Singapore (4 Miles Per Dollar)",
           "https://suitesmile.com/best-miles-credit-cards-singapore/", "2026-11-14")
R, N, A = "recommend", "neutral", "avoid"
s = "Best 4 mpd cards (ranked): "
add(SS_BEST, "Citi Rewards", s + "online, in-person shopping, overseas via Amaze, ride-hailing, food delivery", 1, R,
    "4.5/5. 'Start with the Citi Rewards Card, then move down the 4 mpd list for spending categories it doesn't cover'")
add(SS_BEST, "HSBC Revolution", s + "online & contactless incl. dining, flights, hotels", 2, R,
    "4.5/5. 'Earn 4 mpd on online and contactless spending, up to S$1,000 per calendar month. No minimum spending required.'")
add(SS_BEST, "UOB Preferred Platinum Visa", s + "mobile contactless in-person, selected online, dining, groceries", 3, R,
    "4.5/5. 'Earn 4 mpd on mobile contactless (e.g. Google Pay, Apple Pay) and selected online spending, up to S$600 per category'")
add(SS_BEST, "Maybank XL Rewards", s + "dining, shopping, flights, hotels, FCY (age 21-39; S$500 min spend)", 4, R,
    "4.5/5. 'Earn 4 mpd on five bonus categories, including dining, shopping, flights, hotels and foreign currency spend'")
add(SS_BEST, "DBS Woman's World", s + "online", 5, R,
    "4/5. 'Earn 4 mpd on online spending, up to S$1,000 per calendar month. No minimum spending required.'")
add(SS_BEST, "UOB Lady's", s + "one chosen category", 6, R,
    "4/5. 'Earn 4 mpd on one chosen category, up to S$1,000 per calendar month. No minimum spending required.'")
add(SS_BEST, "UOB Visa Signature", s + "local contactless, FCY, petrol (S$1k min per category)", 7, R,
    "4/5. 'Earn 4 mpd on local contactless payments ... and/or foreign currencies'; 'Minimum category spend of S$1,000 per statement month required.'")
add(SS_BEST, "OCBC Rewards", s + "online & in-person shopping", 8, R,
    "4/5. 'Earn 4 mpd on online and in-person shopping, up to S$1,110 per calendar month.'")
add(SS_BEST, "UOB Lady's Solitaire", s + "two chosen categories (higher income)", 9, R,
    "4/5. 'Earn 4 mpd on two chosen categories, up to S$750 per category, per calendar month.'")
add(SS_BEST, "Maybank World Mastercard", s + "petrol, FCY (S$800/S$4,000 min spend)", 10, R,
    "4/5. 'Earn 4 mpd on fuel (no min. spend), and 2.8 or 3.2 mpd on foreign currency spending' with monthly minimums")
s = "Other 4+ mpd cards (niche): "
add(SS_BEST, "DBS yuu", s + "yuu merchants (groceries etc.); treat as cashback", None, N,
    "4.5/5 as cashback. 'this should be treated as a cashback card'; 10 mpd 'is like paying 1.8 cents per mile'")
add(SS_BEST, "SC Beyond", s + "FCY for Priority Private clients (S$1.5m AUM)", None, N,
    "1/5. 4 mpd FCY only for Priority Private, 'with a hefty 3.5% FX fee'; 'non-waivable annual fee of S$1,635'")
add(SS_BEST, "UOB Lady's Solitaire Metal", s + "two chosen categories (invite-only)", None, N,
    "'This “invite-only” card has an annual fee of S$598.99.' 4 mpd on two categories up to S$1,000 each")
add(SS_BEST, "DCS Imperium", s + "FCY with S$4,000/month spend (invite-only)", None, N,
    "'Earn uncapped 4 miles per dollar on foreign currency spending when you spend at least S$4,000 a month.' Fee S$1,294.92")
add(SS_BEST, "Trust Freedom", "No-FX-fee miles card: FCY & general spend after 4 mpd caps", 1, R,
    "4.5/5. 'Maxed out your 4 mpd cards for foreign currency spending? ... Use the Trust Freedom Card for an uncapped earn rate.'")
s = "Consider: 2.8-3.2 mpd cards: "
add(SS_BEST, "SC Journey", s + "online groceries, food delivery, ride-hailing", 1, N,
    "3.5/5. 'Earn 3 mpd on groceries, food deliveries and ride-hailing paid online in SGD, up to S$1,000 per statement month.'")
add(SS_BEST, "KrisFlyer UOB", s + "SIA/Scoot flights, Kris+, Pelago, KrisShop", 2, N,
    "3/5. 'Earn 3 mpd on Singapore Airlines and Scoot flights, Kris+, Pelago and KrisShop.'")
add(SS_BEST, "Maybank Horizon Visa Signature", s + "flights & FCY (S$800 min spend)", 3, N,
    "3/5. 'Earn 2.8 mpd on flight bookings (up to S$10,000 per calendar month) and foreign currency spending (uncapped).'")
s = "Avoid: worst miles cards for spending (ranked bad to worst)"
q = "'Low earn rates (spend with 4 mpd cards instead)'"
add(SS_BEST, "Citi PremierMiles", s, 1, A, f"3/5. {q}: 1.2 mpd local, 2.2 mpd FCY; miles don't expire, 8 transfer partners")
add(SS_BEST, "HSBC TravelOne", s, 2, A, f"3/5. {q}: 1.2 mpd local, 2.4 mpd FCY; 3-year points expiry")
add(SS_BEST, "UOB PRVI Miles", s, 3, A, f"3/5. {q}: 1.4 mpd local, 2.4-3 mpd FCY; 2-year expiry, 'Only 2 useful points transfer partners'")
add(SS_BEST, "DBS Altitude", s, 4, A, f"2.5/5. {q}: 1.3 mpd local, 2.2 mpd FCY")
add(SS_BEST, "DBS Chromo", s, 5, A, "3.5/5 (cashback). 'Low earn rate of 1.3 mpd (spend with better miles cards instead)'; under-30s card")
add(SS_BEST, "OCBC 90°N", s, 6, A, f"2.5/5. {q}: 1.3 mpd local, 2.1 mpd FCY; 'Only 2 useful miles transfer partners'")
add(SS_BEST, "Amex KrisFlyer Ascend", s, 7, A, f"1.5/5. {q}: 1.5 mpd local and FCY")
add(SS_BEST, "Amex KrisFlyer", s, 8, A, f"0.5/5. {q}: 1.3 mpd local and FCY")
s = "Avoid: luxury/lifestyle cards (ranked bad to worst); keep only for perks"
q = "'best used as a last resort ... and/or for non-spending benefits'"
add(SS_BEST, "HSBC Premier Mastercard", s, 1, A, f"3.5/5. 1.68 mpd local, 2.76 mpd FCY; {q}")
add(SS_BEST, "Citi Prestige", s, 2, A, f"3/5. 1.3 mpd local, 2 mpd FCY; S$651.82 fee with 32k miles; {q}")
add(SS_BEST, "DBS Vantage", s, 3, A, f"3/5. 1.4 mpd local, 2.2 mpd FCY; S$599.50 fee with 25k miles; {q}")
add(SS_BEST, "UOB Visa Infinite Metal", s, 4, A, f"2/5. 1.4 mpd local, 2.4 mpd FCY; S$654 fee with 25k miles; {q}")
add(SS_BEST, "OCBC Voyage", s, 5, A, f"2/5. 1.3 mpd local, 2.2 mpd FCY; S$498 fee with 15k miles; {q}")
add(SS_BEST, "SC Visa Infinite", s, 6, A, f"1.5/5. 1-1.4 mpd local, 1-3 mpd FCY; S$599.50 fee with 20k miles; {q}")
add(SS_BEST, "Maybank Visa Infinite", s, 7, A, f"3.5/5. 1.2 mpd local, 2-3.2 mpd FCY (3.2 needs S$4k/month); {q}")
add(SS_BEST, "Amex Platinum Credit Card", s, 8, A, "1.5/5. 'Earn just 0.57 mpd on other spending, even on foreign currencies, with a hefty 3.25% FX fee.'")
add(SS_BEST, "Amex Platinum Charge", s, 9, A, "1/5. 'Earn just 0.63 mpd on other spending'; 6.25 mpd at 10Xcelerator merchants up to S$16k/yr; S$1,744 fee")

SS_STRAT = ("Suitesmile", "My Miles & Credit Card Strategy in 2026",
            "https://suitesmile.com/blog/2026/10/26/miles-credit-card-strategy-singapore/", "2026-10-26")
s = "Author's workhorse (priority order): "
add(SS_STRAT, "Citi Rewards", s + "online, FCY via Amaze, overseas dining, online groceries", 1, R,
    "'awards ultra-flexible miles on a wide range of useful spending categories and is my preferred Miles credit card until the monthly cap is reached'")
add(SS_STRAT, "HSBC Revolution", s + "online shopping, in-person, dining, flights, hotels", 2, R,
    "'once again a key part of my miles strategy, mainly because of its flexible miles'; skips 8 mpd tier (S$50k deposit)")
add(SS_STRAT, "UOB Preferred Platinum Visa", s + "in-person via mobile contactless, dining, groceries", 3, R,
    "'great for in-person spending (via mobile contactless) and selected online spending'; uses it only when MCC is safe")
add(SS_STRAT, "Maybank XL Rewards", s + "in-person shopping, flights & hotels, FCY", 4, R,
    "'The broad foreign transaction category makes it a really easy card to use.' Min spend and 1-year expiry need planning")
add(SS_STRAT, "Maybank XL Cashback", s + "cashback fallback once 4 mpd cards are maxed (not a miles card)", 5, R,
    "'my preferred cashback credit card if/when the 4 mpd miles cards are maxed out'")
add(SS_STRAT, "UOB Lady's", s + "flights, hotels, OTAs (Travel category)", 6, R,
    "'I use it only for flights, hotels and spending on online travel agencies (e.g. Agoda, Trip.com etc.)'")
add(SS_STRAT, "Trust Freedom", s + "FCY and everything else after caps (1.3 mpd, no FX fee)", 7, R,
    "'uncapped miles earn rate on foreign currency spending with no FX fees, essentially making other general spending miles cards irrelevant'")
add(SS_STRAT, "Trust Link", "Low-use: overseas ATM withdrawals (not a miles card)", None, N,
    "'unlimited fee-free overseas ATM withdrawals' when linked to the Trust Savings Account")
add(SS_STRAT, "Citi Prestige", "Low-use/backup: airport lounges, 4th night free, spend under S$5", None, N,
    "'the only card I still pay an annual fee for, as the miles that come with it and non-spending benefits ... make it worthwhile'")
add(SS_STRAT, "Amex True Cashback", "Low-use: utilities, insurance, petrol (SPC), medical (cashback)", None, N,
    "'one of the very few credit cards in Singapore that award miles/cashback on commonly excluded categories'")
add(SS_STRAT, "Citi SMRT", "Low-use: big purchases (cashback, annual cap)", None, N,
    "'the only credit card in Singapore with an annual cap on its bonus earn rate, making it perfect for big purchases'")
add(SS_STRAT, "Mari Credit Card", "Low-use: overseas ATM withdrawals in Japan", None, N,
    "'great for overseas ATM withdrawals in Japan'")
s = "Good card the author doesn't use"
add(SS_STRAT, "DBS Woman's World", s + " (online 4 mpd)", None, N,
    "'with only 2 useful transfer partners and a short expiry term of just 1 year, I prefer to prioritise other versatile cards'")
add(SS_STRAT, "DBS yuu", s + " (yuu merchants; cashback)", None, N,
    "'a fantastic cashback card if you spend at least S$800/month'; won't choose '10 mpd over 18% cash rebate'")
add(SS_STRAT, "UOB Visa Signature", s + " (contactless, FCY)", None, N,
    "'another good miles card if I am 100% sure I can meet the minimum spending requirement'")
s = "Miles cards I AVOID"
q = "avoid 'general spending ones with low earn rates, poor flexibility and over 3% FX fees'"
add(SS_STRAT, "DBS Altitude", s, None, A, f"1.3 mpd local, 2.2 mpd FCY, 2 useful partners; {q}")
add(SS_STRAT, "SC Journey", s, None, A, f"1.2-3 mpd local, 2 mpd FCY, 2 useful partners; {q}")
add(SS_STRAT, "OCBC 90°N", s, None, A, f"1.3 mpd local, 2.1 mpd FCY, 2 useful partners; {q}")
add(SS_STRAT, "DBS Vantage", s + " (also listed as 'Nerfed DBS Vantage Card' in Q4 2026 changes)", None, A,
    f"1.4 mpd local, 2.2 mpd FCY, 3-year expiry, S$599.50 fee; {q}")
add(SS_STRAT, "UOB PRVI Miles", s, None, A, f"1.4 mpd local, 2.4-3 mpd FCY, 2-year expiry, S$261.60 fee with no miles; {q}")
add(SS_STRAT, "Amex KrisFlyer", s, None, A, f"1.3 mpd local and FCY, KrisFlyer only; {q}")
add(SS_STRAT, "Amex KrisFlyer Ascend", s, None, A, f"1.5 mpd local and FCY, KrisFlyer only; {q}")
add(SS_STRAT, "KrisFlyer UOB", s + " (only for heavy SIA/Scoot spenders)", None, A,
    "'Another popular card that I don't use because of poor miles flexibility'")
add(SS_STRAT, "Citi Rewards", "2026 change: Visa version discontinued (Mastercard remains)", None, N,
    "Q4 2026 change list: 'Discontinued Citi Rewards Visa Card'")

SS_AMAZE = ("Suitesmile", "Amaze and Instarem Services Temporarily Suspended",
            "https://suitesmile.com/blog/2026/12/04/amaze-instarem-services-suspended-dec-2026/", "2026-12-04")
add(SS_AMAZE, "Amaze", "FX-fee saver / turns in-person spend 'online' for Citi Rewards (service suspended since 3 Dec 2026)", None, N,
    "4/5. 'All Amaze and Instarem services, including the Amaze Card, are temporarily suspended'; 1% fee on SGD card-linked spend")

# ---------------- SingSaver (affiliate comparison site) ----------------
SG_BEST = ("SingSaver", "Best Air Miles Credit Cards of December 2026",
           "https://www.singsaver.com.sg/credit-card/comparison/best-air-miles-credit-cards", "2026-11-17")
add(SG_BEST, "HSBC Revolution", "Best for airmiles on online shopping and dining", 1, R,
    "3.4/5. '10X Points (equivalent to 4 mpd) on online and contactless spending'; 'No minimum spend required.' 'No annual fee.'")
add(SG_BEST, "Citi PremierMiles", "Best for flexible air miles and no expiry", 2, R,
    "'Citi Miles never expire.' 1.2 mpd local, 2.2 mpd FCY; '11 different airline and hotel transfer partners.'")
add(SG_BEST, "OCBC 90°N", "Best for travel rewards, miles on everything (Visa #3; Mastercard also listed #13)", 3, R,
    "'Earn 1.3 and 2.1 miles per S$1 spent locally and overseas respectively.' 'No expiry on Travel$ earned, and no conversion fee.'")
add(SG_BEST, "DBS Altitude", "Best for earning miles on online travel bookings and daily spend", 4, R,
    "'Up to 1.3 miles per S$1 spent locally'; 'Receive 10,000 bonus miles when you pay the annual fee of S$196.20'")
add(SG_BEST, "DCS Flex", "Best for flexible rewards redemption", 5, R,
    "'Switch your preferred rewards flexibly between cashback, air miles, investment credits or carbon credits'; up to 2.4 mpd FCY")
add(SG_BEST, "Citi Rewards", "Best for online and retail spends", 6, R,
    "'10X rewards points for all online purchases except mobile wallet and travel-related transactions.'")
add(SG_BEST, "UOB Lady's", "Best for women-focused rewards and services", 7, R,
    "3.4/5. 'Pick from 7 rewards categories to earn up to 25X UNI$ for every S$5 spend (10 miles per S$1)' (10 mpd needs Lady's Savings)")
add(SG_BEST, "SC Journey", "Best for miles chasers", 8, R,
    "'Earn 3 miles for every S$1 spent on online transactions from transportation, food delivery, and online grocery merchants.'")
add(SG_BEST, "HSBC TravelOne", "Best for bonus miles and flexible instant transfer", 9, R,
    "'Instant reward redemption with an extensive selection of airline and hotel partners'; 'up to 2.4 miles for your spending'")
add(SG_BEST, "OCBC Rewards", "Best for department stores", 10, R,
    "'Earn 15 OCBC$ (equivalent to 6 miles) per S$1 spent at Watsons and online shopping platforms'")
add(SG_BEST, "Amex KrisFlyer Ascend", "Best for earning KrisFlyer miles on everyday and SIA spend", 11, R,
    "'Earn 2 KrisFlyer miles for every S$1 spent on eligible Singapore Airlines and Scoot flight bookings, KrisShop and Pelago purchases'")
add(SG_BEST, "BOC Elite Miles", "Best for bonus airmiles", 12, R,
    "'Earn 2.8 miles per dollar on overseas spend'; 'Earn 1.4 miles per dollar on local spend'")
add(SG_BEST, "UOB Visa Signature", "Best for contactless, overseas, and petrol transactions", 14, R,
    "2/5. 'Earn 4 miles per dollar on overseas spend in foreign currency'; also 4 mpd on 'local petrol & contactless spend including SimplyGo'")
add(SG_BEST, "UOB PRVI Miles", "Best for high miles on travel and large purchases (no cap)", 15, R,
    "'Earn 3 miles per S$1 spend ... on regional spend in Indonesia, Malaysia, Thailand, Vietnam'; 2.4 mpd other FCY, 1.4 local")
s = "Category pick: "
add(SG_BEST, "HSBC Revolution", s + "dining", 1, R,
    "'a standout pick for diners in Singapore who want to rack up air miles fast without paying an annual fee' (Seedly rating 3.0/5)")
add(SG_BEST, "UOB Lady's Solitaire", s + "dining", 2, R,
    "'an exceptional choice for high-income earners who spend consistently on dining' (Seedly rating 5.0/5)")
add(SG_BEST, "DBS Woman's World", s + "online shopping", 1, R,
    "'an essential card for individuals who carry out the bulk of their shopping online' (Seedly rating 4.7/5)")
add(SG_BEST, "Citi Rewards", s + "online shopping", 2, R,
    "'an exceptionally popular card for individuals who consistently spend online' (Seedly rating 4.4/5)")
add(SG_BEST, "HSBC TravelOne", s + "groceries", 1, R,
    "'a solid pick for travellers who want to earn air miles on everyday essentials like groceries' (Seedly rating 2.5/5)")
add(SG_BEST, "DBS yuu", s + "groceries", 2, R,
    "'an almost unbeatable accrual rate for groceries and daily essentials within the yuu ecosystem' (Seedly rating 2.8/5)")
add(SG_BEST, "KrisFlyer UOB", s + "travel", 1, R,
    "'a compelling option for travellers who want to build their KrisFlyer balance' (Seedly rating 2.4/5)")
add(SG_BEST, "UOB PRVI Miles", s + "travel", 2, R,
    "'one of the strongest general-purpose miles cards with no minimum spend or category caps' (Seedly rating 4.1/5)")
add(SG_BEST, "UOB Preferred Platinum Visa", s + "public transport", 1, R,
    "'an exceptional choice for accruing air miles through public transport (SimplyGo transactions)' (Seedly rating 4.7/5)")
add(SG_BEST, "DBS Altitude", s + "fuel", 1, R,
    "'a dependable choice for drivers who want to earn air miles on their petrol spending' (Seedly rating 4.3/5)")

SG_STRAT = ("SingSaver", "Best Credit Card Strategy Singapore 2026: How to Choose the Best Credit Card for You",
            "https://www.singsaver.com.sg/credit-card/blog/best-credit-card-strategy-singapore-how-to-choose-the-best-credit-card-for-you",
            "2026-05-13")
add(SG_STRAT, "HSBC Revolution", "Online & contactless (also 'Online Shopper' in product table)", None, R,
    "'Up to 8 mpd (for EGA customers) or 4 mpd + Travel Insurance.'")
add(SG_STRAT, "Citi PremierMiles", "'Miles Maximiser' (product table)", None, R, "'2.2 mpd (FCY), 1.2 mpd (Local)'")
add(SG_STRAT, "DBS Altitude", "All-rounder miles", None, R, "'1.3 mpd (Local), 2.2 mpd (Foreign). Points never expire.'")
add(SG_STRAT, "Trust Freedom", "Foreign spend (listed under old name 'Trust Cashback')", None, R, "'0% FX fees and real-time savings tracking.'")
add(SG_STRAT, "UOB PRVI Miles", "High spenders", None, R, "'1.4 mpd (Local), 2.4 mpd (Foreign).'")
add(SG_STRAT, "Citi Rewards", "Stacking: pair with Amaze for overseas shopping", None, R,
    "'bypass the 3.25% foreign transaction fee while still earning 4 mpd on overseas shopping (capped at S$1,000/month)'")
add(SG_STRAT, "Amaze", "Stacking: pair with Citi Rewards for overseas shopping", None, R,
    "'Pair the Instarem Amaze Card with a Citi Rewards Card.'")

SG_OVS = ("SingSaver", "Best Credit Cards For Overseas Spending in Singapore",
          "https://www.singsaver.com.sg/credit-card/blog/best-credit-cards-for-overseas-spending-singapore", "2026-10-01")
add(SG_OVS, "HSBC TravelOne", "Overseas/FCY: most miles; family travel", 1, R,
    "'HSBC TravelOne or UOB PRVI Miles earn up to 2.4 mpd on foreign currency spend.' Insurance 'extends to family members'")
add(SG_OVS, "UOB PRVI Miles", "Overseas/FCY: most miles; online hotel/flight bookings", 2, R,
    "'stands out for its 1.4 mpd earn rate on local spend, among the highest for a general miles card'; up to 8 mpd via UOB Agoda/Expedia links")
add(SG_OVS, "CIMB Visa Infinite", "Overseas: cashback option (S$120k income)", 3, R,
    "'unlimited cashback of 2% on travel, overseas and online foreign currency spend'; S$2,000 monthly minimum")
add(SG_OVS, "Maybank Horizon Visa Signature", "Overseas/FCY & air tickets (S$800 min spend)", None, R,
    "'an uncapped 2.8 mpd on foreign currency spend and air tickets, making it a great choice for your travel expenses'")
add(SG_OVS, "DBS Altitude", "Overseas/FCY", None, N, "'lags a little behind other credit cards for overseas spending'; 3 mpd on Agoda via DBS TMP")
add(SG_OVS, "Trust Freedom", "Overseas: no FCY fee", None, R,
    "'a strong fallback for large overseas purchases or after your other cards hit their bonus caps'")
add(SG_OVS, "Citi Cash Back", "Overseas dining (cashback)", None, R, "'If great food is the reason you travel, the Citi Cash Back Card is worth a look.'")
add(SG_OVS, "HSBC Advance", "Travel bookings in SGD (cashback)", None, N, "'its cashback rate doesn't cover the 3.25% foreign transaction fee'")

# ---------------- Seedly (MoneyHero sister site of SingSaver) ----------------
SD = ("Seedly", "Best Miles Credit Cards By Category: What Card Should I Use?",
      "https://blog.seedly.sg/best-miles-credit-cards-in-singapore/", "2026-07-01")
def sd(cat, items):
    for i, (card, sent, reason) in enumerate(items, 1):
        add(SD, card, cat, i, sent, reason)
sd("Local/general spend", [
    ("Citi Rewards", N, "'should not be treated as a true “general spend” card unless the transaction qualifies for 10X rewards'"),
    ("DBS Vantage", R, "'one of the stronger uncapped local earn rates at 1.5 mpd, but it also comes with a higher income requirement'"),
    ("UOB PRVI Miles", R, "1.4 mpd; with DBS Altitude and OCBC 90°N 'remain straightforward general-spend cards'"),
    ("UOB Visa Infinite Metal", R, "1.4 mpd; S$120k income"),
    ("OCBC 90°N", R, "1.3 mpd; 'more accessible' and 'straightforward general-spend cards'"),
    ("Amex SIA Solitaire PPS", R, "'1.3 mpd / 1.5 mpd above S$3.8k spend per month'; Solitaire PPS members only"),
    ("Amex SIA PPS Club", R, "'1.3 mpd / 1.4 mpd above S$3.8k spend per month'; PPS members only"),
    ("DBS Altitude", R, "1.3 mpd; 'remain straightforward general-spend cards'"),
    ("SC Visa Infinite", R, "'1 mpd / 1.4 mpd above S$2,000 spend per statement month'; S$150k income"),
])
sd("General overseas spend (FCY)", [
    ("UOB Visa Signature", R, "'4 mpd with $1k min. spend'"),
    ("SC Visa Infinite", R, "'1 mpd / 3 mpd with S$2k min. spend'"),
    ("SC Rewards+", R, "'2.9 mpd (Limit of S$2.2k foreign currency spending per membership year)'"),
    ("Maybank Horizon Visa Signature", R, "'2.8 mpd'"),
    ("UOB PRVI Miles", R, "'2.4 mpd'"),
    ("HSBC TravelOne", R, "'2.4 mpd'; S$65k income for most customers"),
    ("UOB Visa Infinite Metal", R, "'2.4 mpd'; S$120k income"),
])
sd("Travel expenses (flights & hotels)", [
    ("Citi PremierMiles", R, "'10 mpd on hotel transactions at Kaligo'; 'some of the clearer official travel-platform bonus offers'"),
    ("UOB PRVI Miles", R, "'up to 8 mpd on selected Expedia hotel/activity bookings and 3 mpd on eligible flights till 31 Mar 2027'"),
    ("DBS Altitude", R, "'Up to 1.3 mpd local and up to 2.2 mpd overseas'"),
    ("UOB Lady's", R, "'4 mpd ... Travel must be chosen as a preferred category, capped at S$1k per month'"),
    ("UOB Lady's Solitaire", R, "'4 mpd ... Travel must be chosen as a preferred category, capped at S$1.5k per month'"),
    ("HSBC Revolution", R, "'can also be useful if the transaction fits their eligible-category rules'"),
    ("DBS Woman's World", R, "'4 mpd (Limit S$1k per month)'; S$80k income"),
])
sd("Online shopping", [
    ("OCBC Rewards", R, "'4 mpd on online and retail purchases (Limit 10,000 bonus OCBC$ per month)'"),
    ("UOB Preferred Platinum Visa", R, "'4 mpd on selected online transactions and mobile contactless spend'; ~S$600 cap per category"),
    ("HSBC Revolution", R, "'Up to 4 mpd, or up to 8 mpd with qualifying HSBC Everyday Global Account relationship'"),
    ("Citi Rewards", R, "'4 mpd on online transactions (Limit S$1k per statement month)'"),
    ("DBS Woman's World", R, "'4 mpd on online purchases (Limit S$1k per month)'"),
])
sd("Shopping (in-store/retail)", [
    ("Amex Platinum Charge", N, "'the previous 7.8 mpd figure should be updated'; now 'about 5.68 mpd' on first S$16k at 10Xcelerator"),
    ("UOB Lady's", R, "'6 mpd (Fashion must be chosen as a preferred category, capped at $1k per month)'"),
    ("UOB Lady's Solitaire", R, "'6 mpd (Fashion must be chosen as a preferred category, capped at $3k per month)'"),
    ("OCBC Rewards", R, "'4 mpd on retail purchases (Limit $1,100 per calendar month)' (listed as OCBC Titanium Rewards)"),
    ("HSBC Revolution", R, "'4 mpd on contactless spending and online transactions (Limit $1K per month)'"),
    ("Citi Rewards", R, "'4 mpd on online transactions (Limit $1k per statement month)'"),
])
sd("Dining", [
    ("UOB Lady's", R, "'one of the cleaner choices if Dining is selected as your preferred category'"),
    ("UOB Lady's Solitaire", R, "'4 mpd on Dining if selected'; S$750 per category cap; S$120k income"),
    ("Maybank World Mastercard", R, "'can also work well, but only at selected merchants'"),
])
sd("Groceries", [
    ("UOB Lady's", R, "'4 mpd on Family if selected'; 'do check the latest supermarket exclusions before relying on it'"),
    ("UOB Lady's Solitaire", R, "'4 mpd on Family if selected'; S$120k income"),
    ("Citi Rewards", R, "'4 mpd on eligible online grocery transactions, capped at S$1,000 per statement month'"),
    ("UOB Preferred Platinum Visa", R, "'4 mpd on selected online transactions and mobile contactless spend, subject to split category caps'"),
    ("DBS Woman's World", R, "'4 mpd on online purchases, capped at S$1,000 per calendar month'"),
    ("UOB Visa Signature", R, "'4 mpd on eligible contactless spend if the relevant category minimum is met'"),
    ("SC Journey", R, "'3 mpd on selected bonus categories including online groceries, capped at S$1,000 per statement month'"),
])
sd("Petrol", [
    ("UOB Lady's", R, "'4 mpd (Transport must be selected as preferred category, capped at S$1k per month)'"),
    ("UOB Lady's Solitaire", R, "'4 mpd (Transport must be selected as preferred category, capped at S$1.5k per month)'"),
    ("UOB Visa Signature", R, "'check the exact petrol-station exclusions and category minimum spend before relying on the 4 mpd rate'"),
    ("Maybank World Mastercard", R, "'4 mpd on petrol'; 'offers 10X TREATS Points at petrol stations in Singapore'"),
])
sd("Public transport", [
    ("UOB Lady's", R, "'UOB Lady’s works if you select Transport as your preferred category.'"),
    ("UOB Lady's Solitaire", R, "'4 mpd on Transport if selected'; S$120k income"),
    ("KrisFlyer UOB", R, "'can also work, but only if you meet the annual Singapore Airlines, Scoot, or KrisShop spend requirement'"),
])
sd("Mobile payments (contactless)", [
    ("UOB Preferred Platinum Visa", R, "'still one of the better cards for mobile contactless spending, but the monthly cap has changed'"),
    ("UOB Visa Signature", R, "'4 mpd on eligible contactless/SimplyGo/petrol category spend if the category minimum is met'"),
    ("HSBC Revolution", R, "'Up to 4 mpd, or up to 8 mpd with qualifying HSBC Everyday Global Account relationship, on eligible contactless spend'"),
])

# ---------------- Mainly Miles (reviews; read via WebFetch) ----------------
def mm(card, url, date, use_case, sent, reason, title=None):
    add(("Mainly Miles", title or f"Mainly Miles review: {card} (2026)", url, date), card, use_case, None, sent, reason)
b = "4 mpd bonus card: "
g = "General spend: "
mm("HSBC Revolution", "https://mainlymiles.com/2026/08/12/hsbc-revolution-review-2026/", "2026-08-12",
   b + "online & contactless, no annual fee", R, "4.5/5. 'If you can get approved, get it.'")
mm("Maybank XL Rewards", "https://mainlymiles.com/review/maybank-xl-rewards", "2026-10-02",
   b + "FCY & selected local spend (under 40 at application)", R,
   "4/5. 'a compelling proposition' but 'demands careful consistent use to justify its place.'")
mm("UOB Visa Signature", "https://mainlymiles.com/review/uob-visa-signature", "2026-10-23",
   b + "FCY, petrol, contactless, SimplyGo (S$2,400 monthly cap)", R,
   "4/5. 'one of the more rewarding routes to 4 mpd in Singapore'; 'rewards the attentive, but quietly costs the careless.'")
mm("Citi Rewards", "https://mainlymiles.com/2026/08/18/citi-rewards-card-review-2026/", "2026-08-18",
   b + "shopping & online, not travel", R,
   "3.5/5. 'It's been a year of subtraction for this card.' Still 'enough to keep it in most miles-chasers' wallets'")
mm("DBS Woman's World", "https://mainlymiles.com/2026/02/11/dbs-wwmc-review-2026/", "2026-08-06",
   b + "online only (cap now S$1,000/month)", R,
   "3.5/5. 'only one valuable use ... spending up to $1,000 per month on eligible online transactions.'")
mm("UOB Lady's", "https://mainlymiles.com/2026/10/26/uob-ladys-cards-review-2026/", "2026-10-26",
   b + "one chosen category, switchable quarterly", R,
   "3.5/5. 'For most readers, the entry-level Lady's Card is the one to get.'")
mm("UOB Preferred Platinum Visa", "https://mainlymiles.com/review/uob-preferred-visa", "2026-10-23",
   b + "contactless & selected online (S$600 buckets)", R,
   "3.5/5. 'one of the more accessible routes to 4 mpd' but 'rewards the attentive and quietly punishes everyone else'")
mm("OCBC Rewards", "https://mainlymiles.com/2026/01/22/ocbc-rewards-card-review-2026/", "2026-01-23",
   b + "selected shopping (devalued)", N,
   "2.5/5. 'a very limited use case, which is a shame because it was once a must-have.'")
mm("HSBC Premier Mastercard", "https://mainlymiles.com/review/hsbc-pm", "2026-10-30",
   g + "best local earn rate; HSBC Premier customers only", R,
   "4.5/5. 'very few weaknesses – it's really just a question of whether you can get one!'")
mm("Citi PremierMiles", "https://mainlymiles.com/review/citi-premiermiles", "2026-10-23",
   g + "all-rounder; miles never expire, 11 partners", R,
   "3.5/5. 'One of the better general spend cards to have in your miles earning wallet, in our opinion.'")
mm("UOB PRVI Miles", "https://mainlymiles.com/2026/10/09/uob-prvi-miles-review-2026/", "2026-10-09",
   g + "uncapped FCY incl. 3 mpd in four SE Asian currencies", R,
   "3.5/5. 'better than they were, at least in Visa and Mastercard form.'")
mm("HSBC TravelOne", "https://mainlymiles.com/2026/10/21/hsbc-travelone-review-2026/", "2026-11-03",
   g + "FCY; 20 transfer partners (poor 3:1 KrisFlyer ratio)", N,
   "3.5/5. 'For KrisFlyer collectors, it's a card for the welcome bonus alone.'")
mm("Maybank Horizon Visa Signature", "https://mainlymiles.com/review/maybank-hvs", "2026-11-10",
   g + "FCY & air tickets", N,
   "3.5/5. 'uncapped 2.8 mpd on all overseas spend, but watch out for lousy local earn rates and 12-month points expiry.'")
mm("Maybank World Mastercard", "https://mainlymiles.com/review/maybank-world-mc", "2026-11-22",
   g + "FCY 3.2 mpd if S$4,000/month; petrol", N, "3.5/5. 'it's a poor choice for anything else.'")
mm("BOC Elite Miles", "https://mainlymiles.com/2026/08/22/boc-elite-miles-world-mastercard-review-2026/", "2026-10-16",
   g + "top uncapped earn rates (paper transfers)", N,
   "3/5. 'On earning alone, the BOC Elite Miles card is hard to beat' 'But the surrounding package asks a lot of you.'")
mm("KrisFlyer UOB", "https://mainlymiles.com/2026/05/28/krisflyer-uob-credit-card-review-2026/", "2026-09-23",
   g + "SIA Group spend; uncapped 2.4 mpd categories", N,
   "3/5. 'a decent but patience-testing option for high spenders.'")
mm("DBS Altitude", "https://mainlymiles.com/2026/01/26/dbs-altitude-review-2026/", "2026-11-03",
   g + "entry-level (lost bonus categories)", N,
   "2.5/5. 'remains a competitive entry-level miles card' but losing bonus categories 'left the card feeling a little stripped back'")
mm("OCBC 90°N", "https://mainlymiles.com/2026/08/31/ocbc-90n-card-review-2026/", "2026-09-24",
   g + "miles never expire, middling earn rate", N,
   "2.5/5. 'only four of those nine transfer partners are worth using, one of which is KrisFlyer.'")
mm("SC Journey", "https://mainlymiles.com/review/sc-journey", "2026-09-24",
   "Mop-up card: online transport, food delivery, groceries (3 mpd)", N,
   "2.5/5. 'that consistency has become stagnation.' Use for 'mopping up ... once your better cards are capped out.'")
mm("Amex KrisFlyer", "https://mainlymiles.com/review/kf-amex-blue", "2026-10-19",
   "Sign-up bonus and Amex Offers only", A, "2/5. 'not a card to spend with.' 'It is, however, a card worth acquiring.'")
mm("Amex KrisFlyer Ascend", "https://mainlymiles.com/review/kf-amex-ascend", "2026-10-07",
   "First-year bonus only", A, "2/5. 'easy to justify for a year, and much harder to justify after that.'")
mm("DBS Vantage", "https://mainlymiles.com/review/dbs-vantage", "2026-11-14",
   "High-income general spend; sign-up bonus play", N,
   "3/5. 'pick up for its first-year sign-up bonus when a strong offer is running, then cancel before the second-year fee.'")
mm("Citi Prestige", "https://mainlymiles.com/review/citi-prestige", "2026-10-23",
   "High-income: 4th night free, 32k renewal miles", A, "2.5/5. 'the Citi Prestige card is now a difficult proposition for most'")
HUB = "https://mainlymiles.com/credit-cards/"
for card, uc, sent, reason in [
    ("HSBC Visa Infinite", "High-income: lounges, limo rides", N, "'Unlimited lounge access and up to 24 limo rides, for a large fee'"),
    ("OCBC Voyage", "High-income: flexible Voyage Miles", N, "'Flexible Voyage Miles you can redeem on any airline, at any time'"),
    ("SC Beyond", "High-income: local earn, lounges", N, "'Top local earn rate and unlimited lounge access, but S$1,635 fee never waived'"),
    ("SC Visa Infinite", "High-income: FCY", A, "'3 mpd overseas - but not much else to speak of'"),
    ("UOB Visa Infinite Metal", "High-income: renewal miles", A, "'25k renewal miles and free transfers, but the cheaper PRVI Miles earns the same'"),
]:
    add(("Mainly Miles", "Credit Cards (comparison hub, 28 cards)", HUB, "2026-12-01"), card, uc, None, sent, reason)

# sanity: reason length
for r in rows:
    n = len(r["reason"].split())
    if n > 30:
        print("LONG", n, r["site"], r["card"], r["reason"])
json.dump(rows, open(OUT, "w"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(rows), Counter(r["site"] for r in rows))
print("unique cards per site:", {s: len({r['card'] for r in rows if r['site'] == s}) for s in {r['site'] for r in rows}})
