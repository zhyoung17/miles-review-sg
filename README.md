# Singapore miles card tier list

A consensus S-to-D tier list of 43 Singapore miles credit cards, built from what the main Singapore miles sites and one TikTok creator say about them. Tap any card for its earn rates, caps, fees and each site's verdict, and drag the weights to re-rank the board.

**Live page:** https://zhyoung17.github.io/miles-review-sg/

- This ranks opinion, not issuer terms. Caps, fees and earn rates are as each review published them and change often: check the bank's terms before you apply. Not financial advice.

## Rebuild

Python 3.9+, standard library only. Downloads go to `raw/` (git-ignored); the fetchers skip files already there and wait 1.2 s between requests.

## Layout

| Path | Holds |
|---|---|
| `docs/index.html` | The tier list page (GitHub Pages serves this) |
| `data/cards.json` | Everything the page uses, one record per card |
| `data/*.json` | Each source's extracted data |
| `scripts/` | Fetch, extract and build scripts, and the page template |
