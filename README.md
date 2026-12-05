# Singapore miles card tier list

A consensus S-to-D tier list of 43 Singapore miles credit cards, built from what the main Singapore miles sites say about them. Tap any card for its earn rates, caps, fees and each site's verdict, and drag the weights to re-rank the board.

**Live page:** https://zhyoung17.github.io/miles-review-sg/ (once GitHub Pages is on: Settings → Pages → Deploy from a branch → `main`, folder `/docs`)

## Snapshot, 5 Dec 2026

| Tier | Cards (score out of 100) |
|---|---|
| S | HSBC Revolution 94, Maybank XL Rewards 92, DBS yuu 92, Trust Freedom 91, Citi Rewards 90, UOB Preferred Visa 90 |
| A | UOB Visa Signature 89, DBS Woman's World 86, UOB Lady's 84, Maybank World MC 82, Maybank Horizon 79 |
| B | OCBC Rewards 76, HSBC Premier MC 72, BOC Elite Miles 68, KrisFlyer UOB 67, HSBC TravelOne 63, Citi PremierMiles 59, AMEX Platinum Credit 56, UOB PRVI Miles 53 |
| C | DBS Vantage, Chocolate Visa, StanChart Journey, DBS Altitude, OCBC 90°N, OCBC VOYAGE, Citi Prestige, StanChart Beyond, OCBC Premier VI |
| D | AMEX Platinum Charge, StanChart Smart, AMEX KrisFlyer, Maybank Visa Infinite, StanChart Visa Infinite, AMEX Solitaire PPS, AMEX KrisFlyer Ascend, AMEX HighFlyer, UOB Visa Infinite Metal, DCS Imperium, AMEX PPS, DBS Chromo |

Unrated: Citi ULTIMA, DBS Insignia and UOB Reserve (S$500k income; The MileLion gives no verdict at that level).

## How the score works

Each card gets up to seven signals from 0 to 1. The weighted average is its score out of 100.

| Signal | Weight | What it is |
|---|---:|---|
| MileLion verdict | 25 | Take It 1, Take It Or Leave It 0.5, Leave It 0 |
| MileLion's own lineup | 10 | In his 2026 "minipack" 1; in his own 2026 cards 0.8; best pick for a category only 0.4 |
| Suitesmile | 20 | Its /5 score; a card also on one of its avoid lists gets a 0 averaged in |
| Mainly Miles | 20 | Its /5 review score |
| SingSaver / Seedly | 5 | Their best-card lists: recommend 1, neutral 0.5, avoid 0 |
| Seedly stars | 10 | User rating, pulled toward 3.4 stars when reviews are few; pages with no review in two years count half |
| Access | 10 | Income bar and annual fee |

- Each site's /5 scores are stretched to that site's own range (Suitesmile 0.5 to 4.5, Mainly Miles 2 to 4.5), so a harsh grader counts the same as a generous one.
- A site that hasn't reviewed a card drops out for that card, and the other weights fill in. Cards Mainly Miles hasn't reviewed (DBS yuu, Trust Freedom) therefore rank on fewer signals.
- Tiers: S 90+, A 78+, B 50+, C 35+, D below.

## Sources

- The MileLion: [credit card reviews](https://milelion.com/credit-card-reviews/) (43 reviews, Aug 2025 to Dec 2026) and [The MileLion's 2026 Credit Card Strategy](https://milelion.com/2026/10/29/the-milelions-2026-credit-card-strategy/)
- Suitesmile: [Best Miles Credit Cards in Singapore](https://suitesmile.com/best-miles-credit-cards-singapore/) (updated 14 Nov 2026) and [My Miles & Credit Card Strategy in 2026](https://suitesmile.com/blog/2026/10/26/miles-credit-card-strategy-singapore/)
- Mainly Miles: [credit card reviews and hub](https://mainlymiles.com/credit-cards/) (updated 1 Dec 2026)
- SingSaver: [Best Air Miles Credit Cards of December 2026](https://www.singsaver.com.sg/credit-card/comparison/best-air-miles-credit-cards); Seedly blog: [Best Miles Credit Cards By Category](https://blog.seedly.sg/best-miles-credit-cards-in-singapore/) (1 Jul 2026)
- Seedly: [credit card user reviews](https://seedly.sg/reviews/credit-cards)

## Caveats

- This ranks opinion, not issuer terms. Caps, fees and earn rates are as each review published them and change often: check the bank's terms before you apply. Not financial advice.
- SingSaver and Seedly share an owner (MoneyHero) and are paid per application, so together they get a small weight. Suitesmile and The MileLion also carry affiliate or referral links.
- Most Seedly reviews predate 2025. Seedly's Trust page covers Trust Link and Trust Cashback, not Trust Freedom, so Trust has no crowd score.
- Mainly Miles blocks scripts, so its scores and quotes were read by hand and entered in `scripts/expert_picks.py`.
- Amaze and Instarem services were suspended from 3 Dec 2026 (reported by Suitesmile). Citi Rewards + Amaze earns no bonus on foreign currency until it is back.
- Quotes are short excerpts with links; they belong to their publishers. This project isn't affiliated with any bank or site.

## Rebuild

Python 3.9+, standard library only. Downloads go to `raw/` (git-ignored); the fetchers skip files already there and wait 1.2 s between requests.

```bash
cd scripts
python3 fetch_milelion.py      # MileLion reviews + strategy post, via the WordPress API
python3 fetch_seedly.py        # Seedly listing and reviews, via its public API
python3 extract_milelion.py    # verdicts, specs, strategy tables -> data/
python3 build_seedly.py        # -> data/seedly_ratings.json
python3 expert_picks.py        # hand-entered Suitesmile, Mainly Miles, SingSaver, Seedly picks -> data/expert_picks.json
python3 curate.py              # caps, minimum spend, segments -> data/cards_curated.json
python3 build.py               # -> data/cards.json and docs/index.html
```

To refresh the expert picks, re-read the articles and edit the rows in `scripts/expert_picks.py`. To change the default weights or tier cut-offs, edit `DEF` and `TIERS` in `scripts/template.html`.

## Layout

| Path | Holds |
|---|---|
| `docs/index.html` | The tier list page (GitHub Pages serves this) |
| `data/cards.json` | Everything the page uses, one record per card |
| `data/*.json` | Each source's extracted data |
| `scripts/` | Fetch, extract and build scripts, and the page template |
