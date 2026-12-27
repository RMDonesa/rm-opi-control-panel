const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const pure = require('../static/js/solar_graph_nav.js');

const NAV_SRC = fs.readFileSync(path.join(__dirname, '..', 'static', 'js', 'solar_graph_nav.js'), 'utf8');

test('shiftDay and formatDay handle month/year rollovers without UTC drift', () => {
  assert.equal(pure.shiftDay('2026-06-08', -1), '2026-06-07');
  assert.equal(pure.shiftDay('2026-05-01', -1), '2026-04-30');
  assert.equal(pure.shiftDay('2026-12-31', 1), '2027-01-01');
  assert.equal(pure.formatDay('2026-06-08'), 'Jun 8, 2026');
  assert.equal(pure.shiftDay('bad', -1), null);
});

test('navigator switches between Live 24h and past dates, clamps minDate, and jumps from brownouts', () => {
  const mk = () => ({ value: '', min: '', max: '', disabled: false, textContent: '', dataset: {}, attrs: {}, scrolled: false,
    setAttribute(k, v) { this.attrs[k] = String(v); }, scrollIntoView() { this.scrolled = true; } });
  const nodes = { 'solar-graph-nav': mk(), 'sg-prev': mk(), 'sg-date': mk(), 'sg-next': mk(), 'sg-live': mk(), 'sg-status': mk() };
  let onReady = null;
  const loads = [];
  const win = { loadSolarGraph: (force) => loads.push({ force, url: win.solarGraphNav.getUrl() }) };
  const ctx = {
    window: win,
    document: {
      documentElement: { classList: { contains: () => false } },
      getElementById: (id) => nodes[id] || null,
      addEventListener: (ev, fn) => { if (ev === 'DOMContentLoaded') onReady = fn; },
    },
    Date, Number, String, Boolean, encodeURIComponent,
  };
  vm.runInNewContext(NAV_SRC, ctx);
  onReady();

  const nav = win.solarGraphNav;
  assert.equal(nav.getUrl(), '/solar/graph_data');
  assert.equal(nodes['sg-next'].disabled, true);
  assert.equal(nodes['sg-live'].attrs['aria-pressed'], 'true');

  nav.onLoaded(288, '2026-05-06');
  assert.equal(nodes['sg-date'].min, '2026-05-06');

  // Jump from a brownout to June 8
  nav.openDate('2026-06-08');
  assert.equal(nodes['solar-graph-nav'].scrolled, true);
  assert.equal(loads.at(-1).url, '/solar/graph_data?date=2026-06-08');
  assert.equal(nodes['sg-live'].attrs['aria-pressed'], 'false');
  nav.onLoaded(288, '2026-05-06');
  assert.equal(nav.shouldSkipAuto(), true);
  assert.equal(nodes['sg-status'].textContent, 'Jun 8, 2026 · 288 readings');

  // Empty day before minDate explains 5-min start date
  nav.openDate('2026-04-20');
  nav.onEmpty('2026-05-06');
  assert.match(nodes['sg-status'].textContent, /May 6, 2026/);
  assert.equal(nodes['sg-prev'].disabled, true);

  // Live 24h resets to rolling endpoint
  nodes['sg-live'].onclick();
  assert.equal(nav.getUrl(), '/solar/graph_data');
  assert.equal(nodes['sg-live'].attrs['aria-pressed'], 'true');
});
