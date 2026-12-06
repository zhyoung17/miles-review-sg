// Tests for the "Which card where" engine, run on the rules exactly as the built page embeds them.
//     node scripts/test_wallet.js        (run python3 build.py first)
// Exits 1 on any failure.
const fs = require('fs'), path = require('path'), assert = require('assert');
const W = require('./wallet.js');

const html = fs.readFileSync(path.join(__dirname, '..', 'docs', 'index.html'), 'utf8');
const m = html.match(/const DATA = (\{.*?\});\nconst CARDS/s);
assert(m, 'no DATA in docs/index.html: run python3 build.py');
const DATA = JSON.parse(m[1]);
const RULES = Object.fromEntries(DATA.rules.map(r => [r.id, r]));
const NAMES = Object.fromEntries(DATA.cards.map(c => [c.id, c.name]));
const TODAY = new Date('2026-12-06T00:00:00');
const MILELION = DATA.cards.filter(c => c.ml_wallet_2026).map(c => c.id);

const wallet = ids => ids.map(id => { assert(RULES[id], 'unknown card ' + id); return RULES[id]; });
const run = (ids, tweak) => { const cards = wallet(ids), S = W.defaults(cards); if (tweak) tweak(S); return W.plan(cards, S, TODAY, NAMES); };
const cell = (p, mode, cat) => p.modes[mode].find(x => x.cat === cat);
const first = (p, mode, cat) => (cell(p, mode, cat).rows[0] || {});

let pass = 0, fail = 0;
function t(name, fn) {
  try { fn(); pass++; } catch (e) { fail++; console.log('FAIL', name, '\n  ', e.message); }
}

t('every card has rules on the page', () => {
  assert.strictEqual(DATA.rules.length, DATA.cards.length);
  DATA.cards.forEach(c => assert(RULES[c.id], c.id));
});

t("MileLion's wallet matches his own best-card picks", () => {
  const p = run(MILELION);
  assert.strictEqual(MILELION.length, 12);
  assert.strictEqual(first(p, 'tap', 'dining').card, 'hsbc-rev');
  assert.strictEqual(first(p, 'tap', 'groceries').card, 'dbs-yuu');
  assert.strictEqual(first(p, 'tap', 'transport').card, 'dbs-yuu');
  assert.strictEqual(first(p, 'tap', 'petrol').card, 'maybank-world');
  assert.strictEqual(first(p, 'tap', 'travel').card, 'hsbc-rev');
  assert.strictEqual(first(p, 'online', 'food_delivery').card, 'dbs-yuu');
  assert(['citi-rewards', 'dbs-wwmc'].includes(first(p, 'online', 'other').card));
  assert(['uob-ppv', 'uob-vs'].includes(first(p, 'tap', 'other').card));
  assert(first(p, 'tap', 'groceries').merchants.length > 0, 'yuu groceries is merchant-limited');
  assert.strictEqual(first(p, 'tap', 'transport').merchants.length, 0, 'SimplyGo covers all bus and MRT');
});

t('chains: one entry per card, falling rates after any merchant-only lead, at most four stops', () => {
  const p = run(MILELION);
  for (const mode in p.modes) for (const x of p.modes[mode]) {
    const ids = x.rows.map(r => r.card);
    assert.strictEqual(new Set(ids).size, ids.length, `${mode}/${x.cat} repeats a card`);
    assert(x.rows.length <= 4, `${mode}/${x.cat} has ${x.rows.length} stops`);
    const general = x.rows.filter(r => !r.merchants.length).map(r => r.mpd);
    general.forEach((v, i) => assert(i === 0 || v <= general[i - 1], `${mode}/${x.cat} rates rise`));
  }
});

t('empty wallet: nothing to show, no crash', () => {
  const p = run([]);
  for (const mode in p.modes) p.modes[mode].forEach(x => assert(x.none && x.rows.length === 0));
  assert.deepStrictEqual([p.uses.length, p.merchants.length, p.notes.length], [0, 0, 0]);
});

t('a general card alone: base rate everywhere, flagged as a gap', () => {
  const p = run(['citi-pm']);
  const x = cell(p, 'tap', 'dining');
  assert.strictEqual(x.rows[0].card, 'citi-pm');
  assert(x.rows[0].base && x.gap);
  assert.strictEqual(p.uses[0].kind, 'first');
});

t('bills: no-earn categories never show the base rate', () => {
  for (const r of DATA.rules) {
    if (!r.no_earn_categories.includes('bills')) continue;
    const named = r.rules.some(x => x.categories.includes('bills'));
    const x = cell(run([r.id]), 'tap', 'bills');
    if (!named) assert(x.none, `${r.id} earns on bills`);
    assert(!x.gap, 'bills is never a gap');
  }
});

t('a balance or banking-tier bonus counts only when ticked', () => {
  const off = first(run(['hsbc-rev']), 'tap', 'dining');
  const req = W.settings(wallet(['hsbc-rev'])).requires[0];
  assert(req && req.card === 'hsbc-rev');
  const on = first(run(['hsbc-rev'], S => S.met.add(req.text)), 'tap', 'dining');
  assert.strictEqual(off.mpd, 4);
  assert(on.mpd > off.mpd, `ticked: ${on.mpd}`);
});

t("UOB Lady's earns only on the picked category, and its cap is shared only with what you picked", () => {
  const dining = run(['uob-ladys']);
  assert.strictEqual(first(dining, 'tap', 'dining').mpd, 4);
  assert(!/pharmacy|travel/.test(first(dining, 'tap', 'dining').cap), first(dining, 'tap', 'dining').cap);
  const travel = run(['uob-ladys'], S => { S.choices['uob-ladys'] = ['Travel']; });
  assert(first(travel, 'tap', 'dining').mpd < 4);
  assert.strictEqual(first(travel, 'tap', 'travel').mpd, 4);
  const sol = run(['uob-ladys'], S => { S.variant['uob-ladys'] = 'Solitaire'; S.choices['uob-ladys'] = ['Dining', 'Travel']; });
  assert.strictEqual(first(sol, 'tap', 'dining').mpd, 4);
  assert.strictEqual(first(sol, 'tap', 'travel').mpd, 4);
  assert(/S\$750/.test(first(sol, 'tap', 'dining').cap));
});

t('foreign currency uses fcy rules and rates', () => {
  const p = run(['citi-pm']);
  assert.strictEqual(first(p, 'abroad', 'dining').mpd, RULES['citi-pm'].base.fcy_mpd);
  assert(cell(p, 'abroad', 'dining').gap, 'a general card abroad is no bonus card');
  assert.strictEqual(first(p, 'abroad', 'dining').fee, RULES['citi-pm'].fcy_fee_pct);
  assert.strictEqual(first(p, 'tap', 'dining').fee, null);
});

t('every card, alone and in the full set, plans without errors and with text in every field', () => {
  const ids = DATA.rules.map(r => r.id);
  for (const set of [...ids.map(id => [id]), ids]) {
    const p = run(set);
    for (const mode in p.modes) for (const x of p.modes[mode]) for (const r of x.rows) {
      assert(typeof r.cap === 'string' && typeof r.min === 'string' && typeof r.alt === 'string', `${set}/${mode}/${x.cat}`);
      assert(r.mpd > 0 && NAMES[r.card], `${set}/${mode}/${x.cat}`);
    }
    p.notes.forEach(n => assert(typeof n === 'string' && n.length < 400 && !/undefined|null|NaN/.test(n), n));
    p.uses.forEach(u => assert(W.KINDS.includes(u.kind) && !/undefined/.test(u.text), u.text));
  }
});

t('promos ending within 120 days are flagged', () => {
  const p = run(['maybank-horizon', 'ocbc-rewards']);
  assert(p.notes.some(n => /ends 31 Jan 2027/.test(n)), p.notes.join(' | '));
});

t('gap filler: recommends open cards you lack, never promos, big minimum spends or invite-only cards', () => {
  const held = wallet(['citi-pm', 'hsbc-rev']), P = W.plan(held, W.defaults(held), TODAY, NAMES);
  const F = W.fill(P, held, DATA.rules, {});
  assert(F.gaps > 0 && F.best.length > 0 && F.best[0].n >= F.best[F.best.length - 1].n);
  for (const mode in F.cells) for (const [cat, f] of Object.entries(F.cells[mode])) {
    const r = RULES[f.card], x = cell(P, mode, cat);
    assert(x.gap && f.mpd > x.best, `${mode}/${cat}`);
    assert(r.status === 'open' && !/invitation/i.test(r.eligibility || '') && !['citi-pm', 'hsbc-rev'].includes(f.card), f.card);
    assert(!/S\$5,000/.test(f.min), f.card + ' ' + f.min);
  }
  assert.strictEqual(F.cells.tap.petrol.card, 'maybank-world');
  const full = wallet(MILELION), PF = W.plan(full, W.defaults(full), TODAY, NAMES);
  assert(W.fill(PF, full, DATA.rules, {}).gaps <= 2, 'a 12-card wallet has few gaps');
});

console.log(`${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
