# Singapore miles card tier list

A consensus S-to-D tier list of 43 Singapore miles credit cards, built from what the main Singapore miles sites and one TikTok creator say about them. Tap any card for its earn rates, caps, fees and each site's verdict, and drag the weights to re-rank the board.

**Live page:** https://zhyoung17.github.io/miles-review-sg/

- This ranks opinion, not issuer terms. Each card's bonus, cap and minimum-spend lines were checked against the banks' own terms on 6 Dec 2026 where possible (see Earn rules); fees are as each review published them. All of it changes often: check the bank's terms before you apply. Not financial advice.

## Rebuild

Python 3.9+, standard library only. Downloads go to `raw/` (git-ignored); the fetchers skip files already there and wait 1.2 s between requests.

## Earn rules

`data/earn_rules.json` holds every card's earn rules in a form code can read, for a planned card-combo feature: pick your cards, see which one to use for each kind of spend. Each rule gives the spend categories, how you pay (online, contactless), the currency, mpd, cap and minimum spend; each card lists its sources, changes since the review and open questions.

- Researched 6 Dec 2026 from The MileLion's reviews and the banks' own pages and T&Cs. 34 of 43 cards were checked against the bank's own terms; the four Maybank cards, three AMEX KrisFlyer cards, BOC Elite Miles and Chocolate rest on reviews (their sites block scripts or publish no terms).
- Check after any edit: `python3 scripts/check_rules.py`. `--milelion` runs The MileLion's own 2026 wallet through the rules to compare with his best-card-by-category picks.

## Layout

| Path | Holds |
|---|---|
| `docs/index.html` | The tier list page (GitHub Pages serves this) |
| `data/cards.json` | Everything the page uses, one record per card |
| `data/earn_rules.json` | Earn rules per card for the card-combo feature, checked by `scripts/check_rules.py` |
| `data/*.json` | Each source's extracted data |
| `scripts/` | Fetch, extract and build scripts, and the page template |
