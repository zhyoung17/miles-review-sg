# Singapore miles card tier list

A consensus S-to-D tier list of 43 Singapore miles credit cards, built from what the main Singapore miles sites and one TikTok creator say about them. Tap any card for its earn rates, caps, fees and each site's verdict, and drag the weights to re-rank the board.

**Which card where:** pick the cards you hold and the page shows, for each kind of spend and way to pay (in shops, online, abroad, online in foreign currency), the card to use first, its cap, and what to switch to after. For each gap it names the card you don't hold that would fill it, and the cards that fill the most gaps overall. It also flags spend no card covers well, cards that add nothing, minimum spends, promos ending soon and merchant bonuses.

**Live page:** https://zhyoung17.github.io/miles-review-sg/

- This ranks opinion, not issuer terms. Each card's bonus, cap and minimum-spend lines were checked against the banks' own terms on 6 Dec 2026 where possible (see Earn rules); fees are as each review published them. All of it changes often: check the bank's terms before you apply. Not financial advice.

## Rebuild

Python 3.9+, standard library only. Downloads go to `raw/` (git-ignored); the fetchers skip files already there and wait 1.2 s between requests.

## Earn rules

`data/earn_rules.json` holds every card's earn rules in a form code can read; the page's Which card where section runs on them. Each rule gives the spend categories, how you pay (online, contactless), the currency, mpd, cap and minimum spend; each card lists its sources, changes since the review and open questions.

- Researched 6 Dec 2026 from The MileLion's reviews and the banks' own pages and T&Cs. 34 of 43 cards were checked against the bank's own terms; the four Maybank cards, three AMEX KrisFlyer cards, BOC Elite Miles and Chocolate rest on reviews (their sites block scripts or publish no terms).
- Check after any edit: `python3 scripts/check_rules.py`. `--milelion` runs The MileLion's own 2026 wallet through the rules to compare with his best-card-by-category picks.
- The engine is `scripts/wallet.js` (plain functions, no page code); `build.py` embeds it and a slimmed copy of the rules in the page. After `python3 scripts/build.py`, run `node scripts/test_wallet.js` (Node 18+) to test it on the rules as the page ships them.
- It ranks by miles per dollar for each kind of spend and shows the order to use cards in. It doesn't track how full each cap is, or weigh fees, sign-up gifts or the value of other points. Rules gated by a balance or banking tier count only when ticked; UOB Lady's uses the categories you pick.

## Layout

| Path | Holds |
|---|---|
| `docs/index.html` | The tier list page (GitHub Pages serves this) |
| `data/cards.json` | Everything the page uses, one record per card |
| `data/earn_rules.json` | Earn rules per card, checked by `scripts/check_rules.py` |
| `scripts/wallet.js` | Which card where engine, inlined into the page; tested by `scripts/test_wallet.js` |
| `data/*.json` | Each source's extracted data |
| `scripts/` | Fetch, extract and build scripts, and the page template |
