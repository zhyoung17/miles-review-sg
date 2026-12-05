# Singapore miles card tier list

A consensus S-to-D tier list of 43 Singapore miles credit cards, built from what the main Singapore miles sites and one TikTok creator say about them. Tap any card for its earn rates, caps, fees and each site's verdict, and drag the weights to re-rank the board.

**Live page:** https://zhyoung17.github.io/miles-review-sg/ (once GitHub Pages is on: Settings → Pages → Deploy from a branch → `main`, folder `/docs`)

## Snapshot, 5 Dec 2026

| Tier | Cards (score out of 100) |
|---|---|
| S | HSBC Revolution 93, DBS yuu 92, Maybank XL Rewards 91, Trust Freedom 91, UOB Visa Signature 90 |
| A | Citi Rewards 89, UOB Preferred Visa 88, DBS Woman's World 87, Maybank World MC 82, UOB Lady's 82, Maybank Horizon 79 |
| B | OCBC Rewards 74, HSBC Premier MC 72, BOC Elite Miles 68, KrisFlyer UOB 66, HSBC TravelOne 59, AMEX Platinum Credit 56, Citi PremierMiles 55, UOB PRVI Miles 53 |
| C | DBS Vantage, Chocolate Visa, StanChart Journey, DBS Altitude, OCBC 90°N, OCBC VOYAGE, Citi Prestige, StanChart Beyond, OCBC Premier VI |
| D | AMEX Platinum Charge, StanChart Smart, Maybank Visa Infinite, AMEX KrisFlyer, StanChart Visa Infinite, AMEX Solitaire PPS, AMEX KrisFlyer Ascend, AMEX HighFlyer, UOB Visa Infinite Metal, DCS Imperium, AMEX PPS, DBS Chromo |

Unrated: Citi ULTIMA, DBS Insignia and UOB Reserve (S$500k income; The MileLion gives no verdict at that level).

## How the score works

Each card gets up to eight signals from 0 to 1. The weighted average is its score out of 100.

| Signal | Weight | What it is |
|---|---:|---|
| MileLion verdict | 25 | Take It 1, Take It Or Leave It 0.5, Leave It 0 |
| MileLion's own lineup | 10 | In his 2026 "minipack" 1; in his own 2026 cards 0.8; best pick for a category only 0.4 |
| Suitesmile | 20 | Its /5 score; a card also on one of its avoid lists gets a 0 averaged in |
| Mainly Miles | 20 | Its /5 review score |
| Tim Talks Money | 10 | His TikTok tiers (S 1, A 0.8, B 0.55, C 0.3, D 0) and 1-10 ratings, averaged; 14 cards |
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
- Tim Talks Money: [TikTok ranking videos](https://www.tiktok.com/@timtalksmoneysg) (Nov 2025 to Nov 2026)
- Seedly: [credit card user reviews](https://seedly.sg/reviews/credit-cards)

## Caveats

- This ranks opinion, not issuer terms. Caps, fees and earn rates are as each review published them and change often: check the bank's terms before you apply. Not financial advice.
- SingSaver and Seedly share an owner (MoneyHero) and are paid per application, so together they get a small weight. Suitesmile and The MileLion also carry affiliate or referral links.
- Most Seedly reviews predate 2025. Seedly's Trust page covers Trust Link and Trust Cashback, not Trust Freedom, so Trust has no crowd score.
- Tim Talks Money's tiers were read off TikTok's machine-made captions, which mangle card names, so each was matched to a card by reading the passage. He ranks only 14 cards, and sells a miles ebook and consulting. His blind ranking is shown as evidence but not scored.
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
python3 fetch_tiktok.py --all-cards   # Tim Talks Money captions -> raw/tiktok/ (needs yt-dlp)
python3 tim_tiers.py           # hand-read tiers and ratings -> data/tim_tiers.json
python3 curate.py              # caps, minimum spend, segments -> data/cards_curated.json
python3 build.py               # -> data/cards.json and docs/index.html
```

To refresh the expert picks, re-read the articles and edit the rows in `scripts/expert_picks.py`. For a new Tim Talks Money ranking video, delete `raw/tiktok/list.json`, run `fetch_tiktok.py`, read the new transcript and add rows to `scripts/tim_tiers.py`. To change the default weights or tier cut-offs, edit `DEF` and `TIERS` in `scripts/template.html`.

## Layout

| Path | Holds |
|---|---|
| `docs/index.html` | The tier list page (GitHub Pages serves this) |
| `data/cards.json` | Everything the page uses, one record per card |
| `data/*.json` | Each source's extracted data |
| `scripts/` | Fetch, extract and build scripts, and the page template |
