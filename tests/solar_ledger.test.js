const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const m = require('../static/js/solar_ledger_model.js');

const LEDGER_SRC = fs.readFileSync(path.join(__dirname, '..', 'static', 'js', 'solar_ledger.js'), 'utf8');

function makeNode(tag) {
  return {
    tagName: tag.toUpperCase(),
    className: '',
    textContent: '',
    value: '',
    hidden: false,
    disabled: false,
    dataset: {},
    attrs: {},
    children: [],
    classList: { _s: new Set(), contains(c) { return this._s.has(c); } },
    setAttribute(k, v) { this.attrs[k] = String(v); },
    append(...nodes) { this.children.push(...nodes); },
    replaceChildren(...nodes) { this.children = [...nodes]; },
    focus() { this.focused = true; },
  };
}

function mountLedger(fetchImpl, confirmImpl = () => true) {
  const ids = [
    'solar-tab', 'solar-ledger', 'sl-state', 'sl-month-label', 'sl-month-php', 'sl-month-sub',
    'sl-life-php', 'sl-life-sub', 'sl-bo-count', 'sl-bo-sub', 'sl-rate-hint', 'sl-admin-bar', 'sl-rate-open',
    'sl-rate-sync', 'sl-cloud-sync', 'sl-sync-msg', 'sl-rate-form', 'sl-rate-month', 'sl-rate-val', 'sl-rate-note',
    'sl-rate-err', 'sl-rate-save', 'sl-rate-cancel', 'sl-months', 'sl-rates-wrap', 'sl-rates-title', 'sl-rates',
    'sl-bo-since', 'sl-glitch-head', 'sl-glitch-detail', 'sl-bo-list', 'sl-bo-older', 'sl-bo-older-title', 'sl-bo-older-list',
  ];
  const nodes = Object.fromEntries(ids.map((id) => [id, makeNode('div')]));
  nodes['solar-ledger'].dataset.state = 'loading';
  nodes['sl-rate-form'].hidden = true;
  let onReady = null;
  let tick = null;
  const ctx = {
    window: { solarLedgerModel: m, confirm: confirmImpl, alert: () => {} },
    document: {
      hidden: false,
      getElementById: (id) => nodes[id] || null,
      createElement: (tag) => makeNode(tag),
      addEventListener: (ev, fn) => { if (ev === 'DOMContentLoaded') onReady = fn; },
    },
    fetch: fetchImpl,
    MutationObserver: class { observe() {} },
    setInterval: (fn) => { tick = fn; return 1; },
    Date, Math, Number, String, Boolean, JSON, Error, Object, Array, encodeURIComponent, parseFloat,
  };
  vm.runInNewContext(LEDGER_SRC, ctx);
  onReady();
  return { nodes, tick };
}

const SAMPLE_PAYLOAD = {
  can_edit: true,
  importing: false,
  savings: {
    current_month: { month: '2026-12', self_kwh: 560.7, grid_import_kwh: 68.2, self_pct: 89.2, rate: 11.45, rate_month: '2026-11', carried: true, saved_php: 6420.02 },
    lifetime: { self_kwh: 1200.5, grid_import_kwh: 200.0, self_pct: 85.7, saved_php: 13500, rated_months: 2, total_months: 3, unrated_first_month: '2026-10' },
    months: [
      { month: '2026-12', self_kwh: 560.7, grid_import_kwh: 68.2, self_pct: 89.2, rate: 11.45, rate_month: '2026-11', carried: true, saved_php: 6420.02 },
      { month: '2026-10', self_kwh: 300.0, grid_import_kwh: 50.0, self_pct: 85.7, rate: null, rate_month: null, carried: false, saved_php: null },
    ],
    rates: [{ month: '2026-11', php_per_kwh: 11.45, note: 'Nov bill' }],
  },
  brownouts: {
    summary: { total_count: 6, this_month_count: 2, total_hours: 4.5, total_backup_kwh: 5.8, active: false },
    events: Array.from({ length: 6 }, (_, i) => ({
      id: 10 - i, started: `2026-12-${String(26 - i).padStart(2, '0')} 14:00`,
      ended: `2026-12-${String(26 - i).padStart(2, '0')} 14:45`, ongoing: false,
      duration_min: 45, start_soc: 85, min_soc: 62, peak_load_w: 1840, backup_kwh: 0.94,
    })),
    glitches: {
      total: 3, this_month: 2, last_at: '2026-12-26 16:40',
      by_code: [{ code: 'inv:14', label: 'Phase fault', count: 0 }, { code: 'inv:17', label: 'Voltage out of range', count: 2 }, { code: 'inv:29', label: 'Frequency out of range', count: 1 }],
    },
  },
};

test('formats PHP amounts, rates, kWh, and watts cleanly', () => {
  assert.equal(m.fmtPhp(null), '–');
  assert.equal(m.fmtPhp(48.5), '₱48.50');
  assert.equal(m.fmtPhp(6420.4), '₱6,420');
  assert.equal(m.fmtRate(11.5), '₱11.50/kWh');
  assert.equal(m.fmtRate(11.4525), '₱11.4525/kWh');
  assert.equal(m.fmtRate(null), 'No rate');
  assert.equal(m.fmtKwh(0.04), '0.04 kWh');
  assert.equal(m.fmtKwh(560.74), '560.7 kWh');
  assert.equal(m.fmtKwh(1234.56), '1,234.6 kWh');
  assert.equal(m.fmtWatts(1842.4), '1,842 W');
});

test('formats months, durations, windows, and SoC ranges', () => {
  assert.equal(m.fmtMonth('2026-12'), 'Dec 2026');
  assert.equal(m.fmtDate('2026-04-17'), 'Apr 17, 2026');
  assert.equal(m.fmtDuration(48), '48 min');
  assert.equal(m.fmtDuration(60), '1h');
  assert.equal(m.fmtDuration(125), '2h 05m');
  assert.equal(m.fmtDuration(1710), '28h 30m');
  assert.equal(m.fmtWindow({ started: '2026-12-26 14:14', ended: '2026-12-26 15:02', ongoing: false }), 'Dec 26, 2:14 PM – 3:02 PM');
  assert.equal(m.fmtWindow({ started: '2026-12-26 23:40', ended: '2026-12-27 00:20', ongoing: false }), 'Dec 26, 11:40 PM – Dec 27, 12:20 AM');
  assert.equal(m.fmtWindow({ started: '2026-12-27 10:02', ended: null, ongoing: true }), 'Ongoing since Dec 27, 10:02 AM');
  assert.equal(m.fmtSocRange(85, 62), '85% → 62% min');
  assert.equal(m.fmtSocRange(82, 82), '82%');
  assert.equal(m.fmtSocRange(null, null), '–');
});

test('formats glitch counter summary separately from brownouts', () => {
  assert.equal(m.fmtGlitchSummary({ total: 0, this_month: 0, by_code: [] }).headline, 'Glitches: 0');
  const some = m.fmtGlitchSummary(SAMPLE_PAYLOAD.brownouts.glitches);
  assert.equal(some.headline, 'Glitches: 3 (2 this mo)');
  assert.equal(some.detail, 'Voltage 2 · Frequency 1 · last Dec 26, 4:40 PM');
});

test('controller renders admin vs member views, brownout overflow, glitches, and rate save', async () => {
  const calls = [];
  const { nodes } = mountLedger(async (url, opts) => {
    calls.push([url, opts]);
    return { ok: true, status: 200, json: async () => (url === '/api/solar/ledger' ? SAMPLE_PAYLOAD : { status: 'success' }) };
  });
  await new Promise((r) => setImmediate(r));
  assert.equal(nodes['solar-ledger'].dataset.state, 'ready');
  assert.equal(nodes['sl-month-php'].textContent, '₱6,420');
  assert.equal(nodes['sl-life-php'].textContent, '₱13,500');
  assert.equal(nodes['sl-bo-count'].textContent, '6');
  assert.equal(nodes['sl-bo-list'].children.length, 5);
  assert.equal(nodes['sl-bo-older'].hidden, false);
  assert.equal(nodes['sl-bo-older-list'].children.length, 1);
  assert.equal(nodes['sl-glitch-head'].textContent, 'Glitches: 3 (2 this mo)');
  assert.equal(nodes['sl-rate-open'].hidden, false);

  // Admin opens and saves a rate
  nodes['sl-rate-open'].onclick();
  assert.equal(nodes['sl-rate-form'].hidden, false);
  nodes['sl-rate-month'].value = '2026-12';
  nodes['sl-rate-val'].value = '12.25';
  nodes['sl-rate-note'].value = 'Dec bill';
  await nodes['sl-rate-form'].onsubmit({ preventDefault() {} });
  assert.equal(calls[1][0], '/api/solar/rates');
  assert.deepEqual(JSON.parse(calls[1][1].body), { month: '2026-12', php_per_kwh: 12.25, note: 'Dec bill' });

  // Member sees read-only ledger (edit & sync controls hidden)
  const { nodes: memberNodes } = mountLedger(async () => ({
    ok: true, status: 200, json: async () => ({ ...SAMPLE_PAYLOAD, can_edit: false }),
  }));
  await new Promise((r) => setImmediate(r));
  assert.equal(memberNodes['sl-admin-bar'].hidden, true);
  assert.equal(memberNodes['sl-rate-open'].hidden, true);
  assert.equal(memberNodes['sl-rate-sync'].hidden, true);
  assert.equal(memberNodes['sl-month-php'].textContent, '₱6,420');

  // Admin clicks Sync SOCOTECO II
  const syncCalls = [];
  const { nodes: syncNodes } = mountLedger(async (url, opts) => {
    syncCalls.push([url, opts]);
    if (url === '/api/solar/rates/sync') {
      return { ok: true, status: 200, json: async () => ({ status: 'success', fetched: 36, saved: 35, skipped_manual: 1, latest: { month: '2026-12', php_per_kwh: 11.6799 } }) };
    }
    return { ok: true, status: 200, json: async () => SAMPLE_PAYLOAD };
  });
  await new Promise((r) => setImmediate(r));
  await syncNodes['sl-rate-sync'].onclick();
  assert.equal(syncCalls[1][0], '/api/solar/rates/sync');
  assert.equal(syncNodes['sl-sync-msg'].textContent, 'Synced 35 of 36 months · latest Dec 2026 (₱11.6799/kWh) · kept 1 manual');

  // Admin clicks Sync GoodWe cloud
  const cloudCalls = [];
  const { nodes: cloudNodes } = mountLedger(async (url, opts) => {
    cloudCalls.push([url, opts]);
    if (url === '/api/solar/cloud/sync') {
      return { ok: true, status: 200, json: async () => ({ status: 'success', since: '2026-04-17', alarms_added: 12, cloud_days: 255, daily_filled: 19 }) };
    }
    return { ok: true, status: 200, json: async () => ({ ...SAMPLE_PAYLOAD, brownouts: { ...SAMPLE_PAYLOAD.brownouts, tracking_since: '2026-04-17' } }) };
  });
  await new Promise((r) => setImmediate(r));
  assert.equal(cloudNodes['sl-bo-since'].textContent, 'Since Apr 17, 2026');
  await cloudNodes['sl-cloud-sync'].onclick();
  assert.equal(cloudCalls[1][0], '/api/solar/cloud/sync');
  assert.equal(cloudNodes['sl-sync-msg'].textContent, 'GoodWe cloud synced since Apr 17, 2026: +12 alarms, 255 archive days · +19 daily filled');
});

test('controller shows error on initial failure and stale when a later refresh fails', async () => {
  const { nodes: errNodes } = mountLedger(async () => ({ ok: false, status: 500, json: async () => ({ message: 'DB busy' }) }));
  await new Promise((r) => setImmediate(r));
  assert.equal(errNodes['solar-ledger'].dataset.state, 'error');
  assert.match(errNodes['sl-state'].textContent, /DB busy/);

  let n = 0;
  const { nodes: staleNodes, tick } = mountLedger(async () => {
    n += 1;
    if (n === 1) return { ok: true, status: 200, json: async () => SAMPLE_PAYLOAD };
    throw new Error('offline');
  });
  await new Promise((r) => setImmediate(r));
  assert.equal(staleNodes['solar-ledger'].dataset.state, 'ready');
  tick();
  await new Promise((r) => setImmediate(r));
  assert.equal(staleNodes['solar-ledger'].dataset.state, 'stale');
  assert.match(staleNodes['sl-state'].textContent, /Could not refresh/);
  assert.equal(staleNodes['sl-month-php'].textContent, '₱6,420');
});
