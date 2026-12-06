"""Merge MileLion, Suitesmile, Mainly Miles, SingSaver/Seedly and Seedly ratings into one
dataset and write the tier-list page to docs/index.html. Scores are computed in the page."""
import json, os, re, unicodedata
from common import DATA, DOCS, ROOT
cards = json.loads((DATA / 'cards_curated.json').read_text())
def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii','ignore').decode().lower()
    s = s.replace('standard chartered','stanchart').replace('american express','amex').replace("'",'').replace('’','')
    return re.sub(r'[^a-z0-9]+',' ', s).strip()
# name -> id matcher: ordered (pattern, id); more specific first
PAT = [('horizon','maybank-horizon'),('solitaire pps','amex-sol-pps'),('singapore krisflyer ascend','amex-kf-ascend'),('singapore krisflyer','amex-kf'),('pps','amex-pps'),('krisflyer ascend','amex-kf-ascend'),('ascend','amex-kf-ascend'),('amex krisflyer','amex-kf'),
 ('highflyer','amex-highflyer'),('platinum charge','amex-plat-charge'),('platinum credit','amex-plat-credit'),('amex platinum','amex-plat-charge'),
 ('krisflyer uob','krisflyer-uob'),('uob krisflyer','krisflyer-uob'),('preferred','uob-ppv'),('ppv','uob-ppv'),('visa signature','uob-vs'),
 ('lady','uob-ladys'),('prvi','uob-prvi'),('uob reserve','uob-reserve'),('visa infinite metal','uob-vi-metal'),('uob visa infinite','uob-vi-metal'),
 ('citi rewards','citi-rewards'),('premiermiles','citi-pm'),('premier miles','citi-pm'),('prestige','citi-prestige'),('ultima','citi-ultima'),
 ('woman','dbs-wwmc'),('wwmc','dbs-wwmc'),('dbs yuu','dbs-yuu'),('yuu','dbs-yuu'),('altitude','dbs-altitude'),('vantage','dbs-vantage'),('insignia','dbs-insignia'),('chromo','dbs-chromo'),
 ('hsbc revolution','hsbc-rev'),('revolution','hsbc-rev'),('travelone','hsbc-travelone'),('hsbc premier','hsbc-premier'),
 ('maybank xl','maybank-xl'),('xl rewards','maybank-xl'),('maybank world','maybank-world'),('horizon','maybank-horizon'),('maybank visa infinite','maybank-vi'),
 ('ocbc rewards','ocbc-rewards'),('titanium','ocbc-rewards'),('90 n','ocbc-90n'),('90n','ocbc-90n'),('voyage','ocbc-voyage'),('ocbc premier','ocbc-premier-vi'),
 ('stanchart journey','sc-journey'),('journey','sc-journey'),('stanchart smart','sc-smart'),('beyond','sc-beyond'),('stanchart visa infinite','sc-vi'),('sc visa infinite','sc-vi'),
 ('trust','trust-freedom'),('chocolate','chocolate'),('boc elite','boc-elite'),('elite miles','boc-elite'),('imperium','dcs-imperium')]
EXCLUDE = ('xl cashback','trust link','solitaire metal x')
def match(name):
    n = norm(name)
    if any(x in n for x in EXCLUDE): return None
    for p,i in PAT:
        if p in n: return i
    return None
byid = {c['id']: c for c in cards}
unmatched = {'seedly': [], 'experts': []}
# Seedly
if (DATA / 'seedly_ratings.json').exists():
    for s in json.loads((DATA / 'seedly_ratings.json').read_text()):
        if s.get('type') == 'cashback': continue
        i = match(s.get('card') or '') or match(s.get('seedly_name') or '')
        if i == 'trust-freedom': continue   # Seedly's Trust page reviews Trust Link / Trust Cashback, not Freedom
        if i and s.get('rating'):
            prev = byid[i].get('seedly')
            if not prev or (s.get('review_count') or 0) > (prev.get('review_count') or 0):
                byid[i]['seedly'] = {k: s.get(k) for k in ('rating','review_count','latest_review_date','url','seedly_name','reviews_last_24m')}
        elif s.get('rating'): unmatched['seedly'].append(s.get('card'))
# Experts: one voice per independent publisher. SingSaver and Seedly are both MoneyHero (affiliate) -> one voice at half weight.
VOICE = {'Suitesmile': ('Suitesmile', 1.0), 'Mainly Miles': ('Mainly Miles', 1.0), 'SingSaver': ('SingSaver / Seedly', 0.5), 'Seedly': ('SingSaver / Seedly', 0.5)}
SM = {'recommend': 1.0, 'neutral': 0.5, 'avoid': 0.0}
sites = ['Suitesmile', 'Mainly Miles', 'SingSaver / Seedly']
rows_by = {}
if (DATA / 'expert_picks.json').exists():
    for e in json.loads((DATA / 'expert_picks.json').read_text()):
        i = match(e.get('card') or '')
        if not i: unmatched['experts'].append(e.get('card')); continue
        rows_by.setdefault(i, []).append(e)
# Each site's /5 scores are stretched to that site's own range across the cards here,
# so a harsh grader (Mainly Miles, 2 to 4.5) and a generous one (Suitesmile, 0.5 to 4.5) count the same.
SCORE_RE = re.compile(r'\s*(\d(?:\.\d)?)/5')
rng = {}
for rows in rows_by.values():
    for e in rows:
        m = SCORE_RE.match(e.get('reason') or '')
        if m and e['site'] in ('Suitesmile', 'Mainly Miles') and '(cashback)' not in (e.get('reason') or '')[:20]:
            lo, hi = rng.get(e['site'], (9, -9)); x = float(m.group(1)); rng[e['site']] = (min(lo, x), max(hi, x))
print('score ranges:', rng)
for i, rows in rows_by.items():
    voices = {}
    for e in rows:
        v, w = VOICE[e['site']]
        d = voices.setdefault(v, {'site': v, 'w': w, 'scored': [], 'raw5': [], 'sent': [], 'avoids': 0, 'uses': [], 'quote': None, 'url': None, 'qset': False})
        m = SCORE_RE.match(e.get('reason') or '')
        miles_score = m and e['site'] in rng and '(cashback)' not in (e.get('reason') or '')[:20]
        if miles_score:
            x = float(m.group(1)); lo, hi = rng[e['site']]
            d['scored'].append((x - lo) / (hi - lo)); d['raw5'].append(x)
        elif e['sentiment'] == 'avoid':
            d['avoids'] += 1   # an explicit avoid-list entry counts as a 0 averaged in with the score
        d['sent'].append(SM.get(e['sentiment'], .5))
        uc = (e.get('use_case') or '').strip()
        if uc and uc not in d['uses']: d['uses'].append(uc)
        q = SCORE_RE.sub('', e.get('reason') or '', count=1).lstrip('. ').strip()
        if q and (d['quote'] is None or (e['sentiment'] != 'neutral' and not d['qset'])):
            d['quote'] = q; d['url'] = e.get('article_url'); d['qset'] = e['sentiment'] != 'neutral'
    out = []
    for v in voices.values():
        sc = sum(v['scored']) / (len(v['scored']) + v['avoids']) if v['scored'] else sum(v['sent']) / len(v['sent'])
        r5 = round(sum(v['raw5']) / len(v['raw5']), 2) if v['raw5'] else None
        out.append({'site': v['site'], 'score': round(sc, 3), 'score5': (('%g' % r5) if r5 else None),
                    'stance': 'recommend' if sc >= .67 else 'avoid' if sc <= .33 else 'mixed',
                    'uses': v['uses'][:3], 'quote': v['quote'], 'url': v['url']})
    out.sort(key=lambda x: sites.index(x['site']))
    byid[i]['experts'] = out
    byid[i]['site_scores'] = {x['site']: x['score'] for x in out}
# Tim Talks Money (TikTok): his S-D tiers and 1-10 ratings, averaged per card. Blind-ranking positions are evidence only.
TIER = {'S': 1.0, 'A': .8, 'B': .55, 'C': .3, 'D': 0.0}
TIM = 'Tim Talks Money'
if (DATA / 'tim_tiers.json').exists():
    by = {}
    for r in json.loads((DATA / 'tim_tiers.json').read_text()): by.setdefault(r['card'], []).append(r)
    for i, rs in by.items():
        vals = [TIER[r['value']] if r['kind'] == 'tier' else (r['value'] - 1) / 9 for r in rs if r['kind'] in ('tier', 'rating')]
        if not vals: continue
        sc = sum(vals) / len(vals)
        rs.sort(key=lambda r: r['date'], reverse=True)
        said = [(r['value'] + ' tier' if r['kind'] == 'tier' else '%d/10' % r['value'] if r['kind'] == 'rating' else 'no. %d of 10 in a blind ranking' % r['value']) + ' (' + r['date'][:7] + ')' for r in rs]
        top = next(r for r in rs if r['quote'])
        byid[i].setdefault('experts', []).append({'site': TIM, 'score': round(sc, 3), 'score5': None, 'label': ', '.join(said),
            'stance': 'recommend' if sc >= .67 else 'avoid' if sc <= .33 else 'mixed', 'uses': [], 'quote': top['quote'], 'url': top['url']})
        byid[i].setdefault('site_scores', {})[TIM] = round(sc, 3)
# Access signal
def money(s):
    m = re.search(r'S\$([\d,]+(?:\.\d+)?)', s or ''); return float(m.group(1).replace(',','')) if m else None
for c in cards:
    inc = c.get('income') or ''
    iv = money(inc)
    if c['id'] in ('hsbc-premier','ocbc-premier-vi','amex-pps','amex-sol-pps','dcs-imperium') or 'invitation' in inc.lower(): isc = .25
    elif iv is None: isc = .9 if c['id'] in ('chocolate','amex-kf','amex-kf-ascend') else .5
    else: isc = 1 if iv <= 30000 else .75 if iv <= 80000 else .5 if iv <= 120000 else .3 if iv <= 200000 else .05
    af = c.get('annual_fee') or ''
    fv = 0 if re.search(r'none', af, re.I) else money(af)
    waiv = bool(re.search(r'FYF|free|waiv', af, re.I))
    fsc = 1 if (fv == 0 or (fv is not None and fv <= 262 and waiv)) else .8 if (fv or 0) <= 262 else .5 if (fv or 0) <= 700 else .15
    c['access'] = round(.7*isc + .3*fsc, 3)
meta = {'scraped': '5 Dec 2026', 'expert_sites': sites, 'alert_cards': ['citi-rewards'], 'alert': 'Amaze and Instarem have been suspended since 3 Dec 2026 after what Instarem calls irregular activity (Suitesmile, updated 5 Dec). Until it is back, Citi Rewards + Amaze earns nothing extra on foreign currency.', 'sources': [
  {'name': 'The MileLion: credit card review index (43 reviews, Aug 2025 to Dec 2026)', 'url': 'https://milelion.com/credit-card-reviews/', 'note': 'verdicts, specs, pros and cons pulled through the site\'s public WordPress API'},
  {'name': "The MileLion's 2026 Credit Card Strategy (29 Oct 2026)", 'url': 'https://milelion.com/2026/10/29/the-milelions-2026-credit-card-strategy/', 'note': 'his own lineup, minipack and best card per category'},
]}
meta['sources'].append({'name': 'Seedly credit card reviews', 'url': 'https://seedly.sg/reviews/credit-cards', 'note': 'star ratings via Seedly\'s public API; most reviews predate 2025, and Seedly\'s Trust page covers Trust Link and Trust Cashback, not Freedom, so Trust has no crowd score'})
meta['sources'] += [
  {'name': 'Suitesmile: Best Miles Credit Cards in Singapore (updated 14 Nov 2026) and My Miles & Credit Card Strategy in 2026 (26 Oct)', 'url': 'https://suitesmile.com/best-miles-credit-cards-singapore/', 'note': 'scores out of 5, ranked picks and an explicit avoid list; has affiliate links'},
  {'name': 'Mainly Miles: 2026 card reviews and credit card hub (updated 1 Dec 2026)', 'url': 'https://mainlymiles.com/credit-cards/', 'note': 'scores out of 5; the site blocks scripts, so scores and quotes came from a single read through a text reader and could not be re-checked'},
  {'name': 'SingSaver: Best Air Miles Credit Cards of December 2026, plus Seedly blog: Best Miles Credit Cards By Category (1 Jul 2026)', 'url': 'https://www.singsaver.com.sg/credit-card/comparison/best-air-miles-credit-cards', 'note': 'both owned by MoneyHero and paid per application, so counted as one voice at half weight'}]
meta['sources'].append({'name': 'Tim Talks Money on TikTok: card tier and 1-10 ranking videos (Nov 2025 to Nov 2026)', 'url': 'https://www.tiktok.com/@timtalksmoneysg', 'note': 'tiers read off TikTok auto-captions for 14 cards; he sells a miles ebook and consulting'})
meta['sources'] += [
  {'name': 'Caps, fees and earn rates change often', 'url': None, 'note': 'check the bank\'s own terms before applying; this page reflects the reviews as published'},
  {'name': 'MileLion links some cards through referral or SingSaver offers; SingSaver is an affiliate comparison site', 'url': None, 'note': 'expert picks are opinion, not neutral data'}]
data = {'cards': cards, 'meta': meta}
# Earn rules for "Which card where": only the fields scripts/wallet.js reads (sources and notes stay in earn_rules.json)
KEEP = ['id', 'status', 'eligibility', 'base', 'fcy_fee_pct', 'no_earn_categories', 'watch_out', 'choose', 'verified']
RK = ['label', 'categories', 'excludes_categories', 'merchants', 'mpd', 'currency', 'channel', 'cap', 'min_spend',
      'requires', 'variant', 'choice', 'active', 'valid_until']
rules = [{**{k: r[k] for k in KEEP}, 'rules': [{k: x[k] for k in RK} for x in r['rules']]}
         for r in json.loads((DATA / 'earn_rules.json').read_text())]
wallet_js = (ROOT / 'scripts' / 'wallet.js').read_text()
assert '</script' not in wallet_js.lower()
html = (ROOT / 'scripts' / 'template.html').read_text().replace('__WALLET__', wallet_js.strip()).replace(
    '__DATA__', json.dumps({**data, 'rules': rules}, ensure_ascii=False).replace('</', '<\\/'))
# GitHub Pages serves the file as is, so give it a full document: doctype, charset, mobile viewport
head, body = html.split('<!--body-->', 1)
page = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '<meta name="description" content="Consensus S-to-D tier list of 43 Singapore miles credit cards from The MileLion, Suitesmile, Mainly Miles, SingSaver/Seedly and Seedly ratings.">\n'
        + head.strip() + '\n</head>\n<body>\n' + body.strip() + '\n</body>\n</html>\n')
DOCS.mkdir(exist_ok=True); (DOCS / 'index.html').write_text(page)
(DATA / 'cards.json').write_text(json.dumps(data, indent=1, ensure_ascii=False))
print('sites:', sites); print('unmatched:', unmatched)
print('seedly matched:', sum(1 for c in cards if c.get('seedly')), ' experts matched:', sum(1 for c in cards if c.get('experts')))
print('html bytes', len(html))
