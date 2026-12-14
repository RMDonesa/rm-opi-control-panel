// Start must begin polling, and Stop must reach the router, or the scan stays armed there.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const src = fs.readFileSync(path.join(__dirname, '../static/js/scripts.js'), 'utf8');
const from = src.indexOf('let enrollEndsAtEpoch');
const section = src.slice(src.lastIndexOf('// =====', src.lastIndexOf('// =====', from) - 1), src.indexOf('// 20. GOODWE SOLAR GRAPH'));
const settle = () => new Promise((r) => setTimeout(r, 10));

function setup(status = {}) {
  const els = {}, calls = [], alerts = [], timers = new Set();
  let id = 0;
  const el = () => ({ innerHTML: '', textContent: '', classList: { add() {}, remove() {}, toggle() {} } });
  const replies = {
    '/api/hotspot/enroll/start': { status: 'scanning', seconds_remaining: 300, baseline_count: 4 },
    '/api/hotspot/enroll/candidates': { status: 'scanning', seconds_remaining: 299, candidates: [], filtered_devices: [] },
    '/api/hotspot/enroll/stop': { status: 'stopped' },
    '/api/hotspot/status': status,
  };
  const ctx = vm.createContext({
    document: { hidden: false, addEventListener() {}, querySelector: () => null, getElementById: (n) => (els[n] ||= el()) },
    localStorage: { getItem: () => 'admin' }, console: { log: (...a) => alerts.push(a.join(' ')) },
    alert: (m) => alerts.push(m), AbortController, setTimeout: () => 0, clearTimeout() {},
    setInterval: () => { timers.add(++id); return id; }, clearInterval: (t) => timers.delete(t),
    fetch: (url) => { calls.push(url); return Promise.resolve({ json: () => replies[url] }); },
  });
  vm.runInContext(section, ctx);
  return { ctx, calls, alerts, timers };
}

test('Start polls for devices, then Stop tells the router and clears the timers', async () => {
  const { ctx, calls, alerts, timers } = setup();
  ctx.startHotspotEnrollScan();
  await settle();
  assert.deepEqual(alerts, []);
  assert.ok(calls.includes('/api/hotspot/enroll/candidates'));
  assert.equal(timers.size, 2);
  ctx.stopHotspotEnrollScan();
  await settle();
  assert.ok(calls.includes('/api/hotspot/enroll/stop'));
  assert.equal(timers.size, 0);
});

test('opening the page works with no scan, and resumes one already running', async () => {
  const idle = setup({ active: false });
  idle.ctx.syncEnrollmentStateFromRouter();
  await settle();
  assert.deepEqual(idle.alerts, []);

  const running = setup({ active: true, seconds_remaining: 120 });
  running.ctx.syncEnrollmentStateFromRouter();
  await settle();
  assert.deepEqual(running.alerts, []);
  assert.ok(running.calls.includes('/api/hotspot/enroll/candidates'));
});
