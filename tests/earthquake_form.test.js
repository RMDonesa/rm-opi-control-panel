// The earthquake alarm form must show the saved values, and must never save an empty sound.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const src = fs.readFileSync(path.join(__dirname, '../static/js/scripts.js'), 'utf8');
const grab = (re) => (src.match(re) || [''])[0];
const fn = (name) => grab(new RegExp(`^function ${name}\\([\\s\\S]*?^}`, 'm'));
const STORED = { sound: 'siren_b', duration: 45, volume: 70 };

// Like a real <select>: only a listed option can be chosen, anything else gives ''.
function fakeSelect() {
  let html = '', value = '';
  const options = () => [...html.matchAll(/value="([^"]*)"/g)].map((m) => m[1]);
  return {
    get innerHTML() { return html; },
    set innerHTML(v) { html = v; value = options()[0] || ''; },
    get value() { return value; },
    set value(v) { value = options().includes(v) ? v : ''; },
  };
}

function setup({ sounds = ['siren_a', 'siren_b'], stored = STORED, failing = '' } = {}) {
  const els = { 'eq-sound-select': fakeSelect(), 'eq-duration': { value: '' }, 'eq-volume': { value: '100' }, 'eq-vol-display': {} };
  const ctx = {
    posts: [], alerts: [], window: {}, console: { error() {} },
    document: { getElementById: (id) => els[id] },
    alert: (m) => ctx.alerts.push(m),
    pollEmergencyStatus() {}, loadAlertCacheStatus() {},
    fetch: async (url, opts) => {
      if (opts) { ctx.posts.push(JSON.parse(opts.body)); return { ok: true, json: async () => ({ status: 'success' }) }; }
      if (url === failing) return { ok: false, status: 500, json: async () => ({ status: 'error', message: 'x' }) };
      return { ok: true, json: async () => (url === '/api/list_sfx' ? { status: 'success', sounds } : stored) };
    },
  };
  vm.createContext(ctx);
  const trigger = grab(/^\s*'alerts-tab': \(\) => \{.*\}/m);
  vm.runInContext([grab(/^let eqSettingsLoaded.*$/m), fn('loadEarthquakeSettings'), fn('saveEarthquakeSettings'),
    `const openAlerts = ({${trigger}})['alerts-tab'];`, 'this.openAlerts = openAlerts;'].join('\n'), ctx);
  return { ctx, els };
}
const settle = () => new Promise((r) => setTimeout(r, 5));

test('opening the Alerts tab fills the form with the saved values', async () => {
  const { ctx, els } = setup();
  ctx.openAlerts();
  await settle();
  assert.equal(els['eq-sound-select'].value, 'siren_b');
  assert.equal(els['eq-duration'].value, 45);
  assert.equal(els['eq-volume'].value, 70);
  assert.equal(els['eq-vol-display'].innerText, '70%');
  ctx.saveEarthquakeSettings();
  assert.deepEqual({ ...ctx.posts[0] }, STORED);
});

test('nothing is saved before the form has loaded', () => {
  const { ctx } = setup();
  ctx.saveEarthquakeSettings();
  assert.equal(ctx.posts.length, 0);
  assert.equal(ctx.alerts.length, 1);
});

for (const failing of ['/api/list_sfx', '/api/earthquake/settings']) {
  test(`nothing is saved when ${failing} fails`, async () => {
    const { ctx } = setup({ failing });
    ctx.openAlerts();
    await settle();
    ctx.saveEarthquakeSettings();
    assert.equal(ctx.posts.length, 0);
    assert.equal(ctx.alerts.length, 1);
  });
}

test('nothing is saved when the sound list is empty or the saved sound is gone', async () => {
  for (const opts of [{ sounds: [] }, { stored: { ...STORED, sound: 'deleted' } }]) {
    const { ctx } = setup(opts);
    ctx.openAlerts();
    await settle();
    ctx.saveEarthquakeSettings();
    assert.equal(ctx.posts.length, 0);
    assert.equal(ctx.alerts.length, 1);
  }
});
