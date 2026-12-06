// Wallet engine: given the cards someone holds, which one to use for each kind of spend.
// Pure functions, no page code: build.py inlines this file into the page, and test_wallet.js runs it under Node.
// Reads the slimmed records of data/earn_rules.json (see build.py) and returns structured results plus short notes.
const WALLET = (() => {
  const CATS = [
    ['dining', 'Dining'], ['food_delivery', 'Food delivery'], ['groceries', 'Groceries'], ['shopping', 'Shopping'],
    ['transport', 'Public transport'], ['ride_hailing', 'Taxis and ride-hailing'], ['petrol', 'Petrol'],
    ['travel', 'Flights and hotels'], ['entertainment', 'Entertainment'], ['health_beauty', 'Pharmacy and beauty'],
    ['bills', 'Bills and insurance'], ['other', 'Everything else'],
  ];
  const CAT = Object.fromEntries(CATS);
  // Short names for running text ("shared with dining, taxis and 3 more")
  const WORD = {food_delivery: 'food delivery', transport: 'public transport', ride_hailing: 'taxis', travel: 'travel',
                health_beauty: 'pharmacy', bills: 'bills', other: 'other spend'};
  const TAP = ['any', 'contactless', 'mobile_contactless', 'online_or_contactless', 'in_person'];
  const WEB = ['any', 'online', 'online_or_contactless'];
  // Tapping assumes a phone wallet, which every contactless rule accepts.
  const MODES = {
    tap: {label: 'In shops', long: 'Tapping your phone in shops in Singapore', chans: TAP, cur: 'sgd',
          cats: ['dining', 'groceries', 'shopping', 'transport', 'ride_hailing', 'petrol', 'travel', 'entertainment', 'health_beauty', 'bills', 'other']},
    online: {label: 'Online', long: 'Paying online or in an app, in SGD', chans: WEB, cur: 'sgd',
             cats: ['food_delivery', 'groceries', 'shopping', 'ride_hailing', 'travel', 'entertainment', 'health_beauty', 'bills', 'other']},
    abroad: {label: 'Abroad', long: 'Tapping your phone overseas', chans: TAP, cur: 'fcy',
             cats: ['dining', 'groceries', 'shopping', 'transport', 'ride_hailing', 'petrol', 'travel', 'entertainment', 'health_beauty', 'other']},
    online_fx: {label: 'Online, foreign currency', long: 'Paying online in a foreign currency', chans: WEB, cur: 'fcy',
                cats: ['shopping', 'travel', 'entertainment', 'other']},
  };
  const PERIOD = {calendar_month: 'a month', statement_month: 'a statement month', calendar_quarter: 'a quarter',
                  calendar_year: 'a year', membership_year: 'a membership year', promo: 'for the promo'};
  const KINDS = ['first', 'backup', 'fallback', 'merchant', 'idle'];  // how a card is used, in the order the page lists them
  // Below this, a cell has no bonus card: general cards earn 1.2 to 1.6 mpd in SGD and 2 to 2.2 mpd in foreign currency
  const BONUS = {sgd: 2, fcy: 3};

  const lc = s => s.charAt(0).toLowerCase() + s.slice(1);
  const word = k => WORD[k] || lc(CAT[k]);
  const list = xs => xs.length > 3 ? `${xs[0]}, ${xs[1]} and ${xs.length - 2} more` : xs.length > 1 ? xs.slice(0, -1).join(', ') + ' and ' + xs[xs.length - 1] : xs.join('');
  const money = n => 'S$' + Math.round(n).toLocaleString('en-US');
  const mpdTxt = n => (Math.round(n * 100) / 100) + ' mpd';
  const day = s => new Date(s + 'T00:00:00');
  const dateTxt = s => day(s).toLocaleDateString('en-GB', {day: 'numeric', month: 'short', year: 'numeric'});

  function ruleOK(card, r, mode, S) {
    const m = MODES[mode];
    if (!r.active || !m.chans.includes(r.channel) || !(r.currency === 'any' || r.currency === m.cur)) return false;
    if (r.requires && !S.met.has(r.requires)) return false;
    if (r.variant && r.variant !== (S.variant[card.id] || null)) return false;
    if (r.choice && !(S.choices[card.id] || []).includes(r.choice)) return false;
    return true;
  }

  // Every way one card earns on one kind of spend. A rule naming the category beats the card's no-earn list
  // (Chocolate's bill payments); a catch-all rule and the base rate don't. "limited" marks a bonus that only
  // named merchants earn; SimplyGo in a merchant list covers all bus and MRT, so transport there isn't limited.
  function options(card, cat, mode, S) {
    const noEarn = card.no_earn_categories.includes(cat), out = [];
    for (const r of card.rules) {
      if (!ruleOK(card, r, mode, S)) continue;
      const named = r.categories.includes(cat);
      const all = !noEarn && r.categories.includes('all') && !r.excludes_categories.includes(cat);
      const limited = r.merchants.length > 0 && !(cat === 'transport' && r.merchants.some(m => /^SimplyGo/.test(m)));
      if (named || all) out.push({card: card.id, mpd: r.mpd, rule: r, limited});
    }
    const b = MODES[mode].cur === 'fcy' ? card.base.fcy_mpd : card.base.local_mpd;
    if (!noEarn && b > 0) out.push({card: card.id, mpd: b, rule: null, limited: false});
    return out;
  }

  const plain = o => !o.rule || (!o.rule.cap && !o.rule.min_spend && !o.limited);
  // Highest mpd first; on a tie, the option with fewer strings attached, then the bigger cap.
  const rank = (a, b) => b.mpd - a.mpd
    || (!!a.rule?.min_spend - !!b.rule?.min_spend) || (a.limited - b.limited)
    || (((b.rule?.cap?.spend) ?? 1e9) - ((a.rule?.cap?.spend) ?? 1e9));

  // Which card first, then what to switch to. One entry per card: at most one merchant-limited bonus that beats
  // the rest, up to two capped or minimum-spend cards, then the best option with no strings (where caps fall back to).
  function chain(cards, cat, mode, S) {
    const all = cards.flatMap(c => options(c, cat, mode, S)).sort(rank), out = [], seen = new Set();
    const add = o => {
      seen.add(o.card);
      // What the same card earns if you miss the minimum spend ("else 2.8 mpd from S$800", "else 1.2 mpd without it")
      const alt = o.rule && o.rule.min_spend ? all.find(x => x.card === o.card && x !== o && x.mpd < o.mpd
        && (!x.rule || !x.rule.min_spend || (x.rule.min_spend.amount ?? 0) < (o.rule.min_spend.amount ?? 0))) : null;
      out.push({...o, alt});
    };
    const fallback = all.find(plain);
    const lead = all.find(o => o.limited);
    const general = all.filter(o => !o.limited);
    if (lead && (!general.length || lead.mpd > general[0].mpd)) add(lead);
    let capped = 0;
    for (const o of general) {
      if (o === fallback) { if (!seen.has(o.card)) add(o); break; }  // caps fall back here; a card already listed shows it as "else"
      if (seen.has(o.card)) continue;
      if (fallback && o.mpd <= fallback.mpd) continue;
      if (capped < 2) { add(o); capped++; }
      else if (!fallback) break;
    }
    return out;
  }

  // "up to S$1,000 a month, shared with shopping and travel". Only rules that apply with these settings share it
  // (UOB Lady's has one cap across seven categories, but you only hold the ones you picked).
  function capTxt(card, o, cat, S) {
    const c = o.rule && o.rule.cap;
    if (!c) return '';
    let t = c.spend ? `up to ${money(c.spend)} ${PERIOD[c.period] || ''}`.trim() : 'capped';
    const mates = new Set();
    card.rules.filter(r => r.active && r.cap && r.cap.bucket === c.bucket
      && (r === o.rule || !S || ((!r.choice || (S.choices[card.id] || []).includes(r.choice)) && (!r.variant || r.variant === S.variant[card.id])
                 && (!r.requires || S.met.has(r.requires)))))
      .forEach(r => r.categories.forEach(k => mates.add(k)));
    mates.delete(cat);
    if (mates.has('all')) t += ', shared with other spend on it';
    else if (mates.size) {
      t += ', shared with ' + list([...mates].filter(k => CAT[k]).map(word));
    }
    return t;
  }

  function minTxt(ms) {
    if (!ms) return '';
    return ms.amount ? `needs ${money(ms.amount)} ${PERIOD[ms.period] || ''}`.trim() : 'needs a minimum spend';
  }

  // What the settings could be, for the cards in this wallet
  function settings(cards) {
    const requires = [], seenReq = new Set();
    for (const c of cards) for (const r of c.rules) {
      if (!r.active || !r.requires || seenReq.has(r.requires)) continue;
      seenReq.add(r.requires); requires.push({text: r.requires, card: c.id});
    }
    const pickers = cards.filter(c => c.rules.some(r => r.choice)).map(c => ({
      card: c.id,
      variants: [...new Set(c.rules.map(r => r.variant).filter(Boolean))],
      choices: [...new Set(c.rules.map(r => r.choice).filter(Boolean))],
      n: v => (v === 'Solitaire' ? 2 : (c.choose && c.choose.n) || 1),
    }));
    return {requires, pickers};
  }

  function defaults(cards) {
    const S = {met: new Set(), variant: {}, choices: {}};
    settings(cards).pickers.forEach(p => {
      S.variant[p.card] = p.variants[0] || null;
      S.choices[p.card] = p.choices.includes('Dining') ? ['Dining'] : p.choices.slice(0, 1);
    });
    return S;
  }

  // "dining and travel (in shops and abroad)": ways to pay with the same list are said once
  const SAY = {tap: 'in shops', online: 'online', abroad: 'abroad', online_fx: 'online in foreign currency'};
  const and = xs => xs.length > 1 ? xs.slice(0, -1).join(', ') + ' and ' + xs[xs.length - 1] : xs[0];
  function where(byMode) {
    const groups = new Map();
    for (const [mode, cats] of Object.entries(byMode)) {
      const n = MODES[mode].cats.filter(k => k !== 'bills').length;
      const k = cats.length >= n - 1 ? 'almost everything' : and(cats);
      groups.set(k, [...(groups.get(k) || []), SAY[mode]]);
    }
    return [...groups].map(([cats, modes]) => `${cats} (${and(modes)})`).join('; ');
  }

  // Gap filler: for each gap in a plan, the card you don't hold that earns most there, and the cards that fix the
  // most gaps overall. Skips closed and invite-only cards and bonuses gated by a balance or banking tier.
  // A pick-your-category card is tried with each category on its own. order: id -> tier-list score, for ties.
  function fill(P, held, all, order) {
    const have = new Set(held.map(c => c.id)), score = id => order[id] || 0;
    const cands = all.filter(c => !have.has(c.id) && c.status === 'open' && !/invitation/i.test(c.eligibility || ''));
    const tries = c => {
      const p = settings([c]).pickers[0];
      if (!p) return [{met: new Set(), variant: {}, choices: {}, pick: null}];
      return p.choices.map(ch => ({met: new Set(), variant: {[c.id]: p.variants[0] || null}, choices: {[c.id]: [ch]}, pick: ch}));
    };
    const cells = {}, tally = new Map();
    for (const mode in P.modes) {
      cells[mode] = {};
      for (const x of P.modes[mode]) {
        if (!x.gap) continue;
        let best = null;
        for (const c of cands) for (const T of tries(c)) {
          // not a short promo, and not a minimum spend most people won't reach
          const o = options(c, x.cat, mode, T).filter(o => !o.limited && !(o.rule && (o.rule.valid_until
            || (o.rule.min_spend && (o.rule.min_spend.amount ?? 0) > 1000)))).sort(rank)[0];
          if (!o || o.mpd < BONUS[MODES[mode].cur] || o.mpd <= x.best) continue;
          const k = c.id + '|' + (T.pick || ''), t = tally.get(k) || {card: c.id, pick: T.pick, n: 0, by: {}};
          t.n++; (t.by[mode] ||= []).push(word(x.cat)); tally.set(k, t);
          const r = best ? rank(o, best.o) : -1;
          if (r < 0 || (r === 0 && score(c.id) > score(best.c.id))) best = {c, o, T};
        }
        if (best) cells[mode][x.cat] = {card: best.c.id, mpd: best.o.mpd, cap: capTxt(best.c, best.o, x.cat, best.T),
          min: minTxt(best.o.rule?.min_spend), pick: best.T.pick, eligibility: best.c.eligibility || ''};
      }
    }
    const top = new Map();
    for (const t of tally.values()) if (!top.has(t.card) || t.n > top.get(t.card).n) top.set(t.card, t);
    const best = [...top.values()].sort((a, b) => b.n - a.n || score(b.card) - score(a.card)).slice(0, 3)
      .map(t => ({card: t.card, n: t.n, pick: t.pick, where: where(t.by)}));
    const gaps = Object.values(P.modes).flat().filter(x => x.gap).length;
    return {cells, best, gaps};
  }

  function plan(cards, S, today, names) {
    const nm = id => names[id] || id;
    const byId = Object.fromEntries(cards.map(c => [c.id, c]));
    const modes = {}, roles = {}, mins = new Map();
    const role = (id, kind, mode, label) => (((roles[id] ||= {})[kind] ||= {})[mode] ||= []).push(label);
    for (const mode of Object.keys(MODES)) {
      modes[mode] = MODES[mode].cats.map(cat => [cat, CAT[cat]]).map(([cat, label]) => {
        const ch = chain(cards, cat, mode, S);
        const rows = ch.map(o => ({card: o.card, mpd: o.mpd, cap: capTxt(byId[o.card], o, cat, S), min: minTxt(o.rule?.min_spend),
          merchants: o.limited ? o.rule.merchants : [], base: !o.rule, label: o.rule ? o.rule.label : 'Base rate',
          alt: o.alt ? `else ${mpdTxt(o.alt.mpd)}${o.alt.rule && o.alt.rule.min_spend ? ' from ' + money(o.alt.rule.min_spend.amount) : ' below that'}` : '',
          ends: o.rule && o.rule.valid_until ? o.rule.valid_until : null,
          fee: MODES[mode].cur === 'fcy' ? byId[o.card].fcy_fee_pct ?? null : null}));
        const general = ch.find(o => !o.limited);
        ch.forEach((o, i) => {
          if (o.rule && o.rule.min_spend && i < 2) mins.set(o.card + '|' + JSON.stringify(o.rule.min_spend), {card: o.card, ms: o.rule.min_spend, mpd: o.mpd});
          const kind = i === 0 ? 'first' : plain(o) && i === ch.length - 1 ? 'fallback' : 'next';
          if (cat !== 'bills' && (i === 0 || o.mpd >= BONUS[MODES[mode].cur] || kind === 'fallback')) role(o.card, kind, mode, word(cat));
        });
        return {cat, label, rows, best: general ? general.mpd : 0, none: !ch.length,
                gap: cat !== 'bills' && (!general || general.mpd < BONUS[MODES[mode].cur])};
      });
    }

    const merchants = cards.flatMap(c => c.rules.filter(r => r.active && r.merchants.length)
      .filter(r => (!r.variant || r.variant === S.variant[c.id]) && (!r.choice || (S.choices[c.id] || []).includes(r.choice)))
      .map(r => ({card: c.id, mpd: r.mpd, label: r.label, merchants: r.merchants, ends: r.valid_until,
                  requires: r.requires && !S.met.has(r.requires) ? r.requires : null,
                  cap: capTxt(c, {rule: r}, null, S), min: minTxt(r.min_spend)})))
      .sort((a, b) => b.mpd - a.mpd);

    const uses = cards.map(c => {
      const r = roles[c.id] || {}, m = merchants.filter(x => x.card === c.id);
      let kind, text;
      if (r.first) { kind = 'first'; text = 'Use first for ' + where(r.first); }
      else if (r.next) { kind = 'backup'; text = 'Use once another card\'s cap fills: ' + where(r.next); }
      else if (r.fallback) { kind = 'fallback'; text = 'Where spend goes once bonus caps fill: ' + where(r.fallback); }
      else if (m.length) { kind = 'merchant'; text = 'Only worth using at its merchant bonuses'; }
      else { kind = 'idle'; text = 'Other cards here already earn as much on everything it covers'; }
      if (r.first && m.length) text += '; plus its merchant bonuses';
      return {card: c.id, kind, text};
    }).sort((a, b) => KINDS.indexOf(a.kind) - KINDS.indexOf(b.kind));

    const notes = [];
    for (const {card, ms, mpd} of mins.values()) {
      notes.push(`${nm(card)}: ${mpdTxt(mpd)} ${minTxt(ms)}.${ms.counts ? ' What counts: ' + lc(ms.counts.replace(/\.$/, '')) + '.' : ''}`);
    }
    const soon = new Date(today.getTime() + 120 * 864e5);
    const ending = cards.flatMap(c => c.rules.filter(r => r.active && r.valid_until && day(r.valid_until) >= today && day(r.valid_until) <= soon)
      .map(r => ({card: c.id, r}))).sort((a, b) => a.r.valid_until.localeCompare(b.r.valid_until));
    const seenEnd = new Set();
    for (const {card, r} of ending) {
      const k = card + r.valid_until;
      if (seenEnd.has(k)) continue;
      seenEnd.add(k);
      notes.push(`${nm(card)}: "${r.label}" ends ${dateTxt(r.valid_until)}.`);
    }
    // Cards that share a caveat (three UOB cards and Shell) get one line
    const said = new Map();
    const say = (id, t) => said.set(t, [...(said.get(t) || []), nm(id)]);
    for (const c of cards) {
      if (c.status === 'closed') notes.push(`${nm(c.id)} is closed to new applicants; the rules still apply if you hold it.`);
      if (c.eligibility && c.status !== 'closed') say(c.id, c.eligibility);
      if (c.watch_out) say(c.id, c.watch_out);
    }
    for (const [t, who] of said) notes.push(`${who.length > 1 ? who.slice(0, -1).join(', ') + ' and ' + who[who.length - 1] : who[0]}: ${t}`);
    const reviewOnly = cards.filter(c => c.verified === 'review_only').map(c => nm(c.id));
    if (reviewOnly.length) notes.push(`Rules for ${reviewOnly.join(', ')} come from reviews only; the bank's own terms couldn't be checked.`);

    return {modes, merchants, uses, notes};
  }

  return {CATS, MODES, BONUS, KINDS, options, chain, settings, defaults, plan, fill, money, mpdTxt, dateTxt};
})();
if (typeof module !== 'undefined') module.exports = WALLET;
