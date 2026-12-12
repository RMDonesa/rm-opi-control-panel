// Opening the Printers tab must load live data, keep polling and fill the switch lists.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const SRC = fs.readFileSync(path.join(__dirname, '../static/js/scripts.js'), 'utf8');
const section = SRC.slice(SRC.indexOf('// 3D PRINTER TELEMETRY'), SRC.indexOf('// URL Hash Tab Router'));

function openPrintersTab(cachedOptions) {
  const selects = {};
  const ctx = {
    console, fetched: [], timers: [], cachedTuyaOptionsHtml: cachedOptions,
    document: {
      getElementById: (id) => (id.startsWith('rule-tuya-')
        ? (selects[id] ??= { value: '', innerHTML: '', options: [], matches: () => false })
        : null),
    },
    window: {}, isTabVisible: () => true, parkCctvStreams() {}, showTab() {},
    setInterval: (fn, ms) => ctx.timers.push({ fn: fn.name, ms }),
    fetch: (url) => { ctx.fetched.push(url); return new Promise(() => {}); },
    getTuyaDevices: async () => [{ id: 'dev', name: 'Strip', ip: '1.2.3.4', mapping: { 3: { type: 'Boolean' }, 9: { type: 'Integer' } } }],
  };
  vm.createContext(ctx);
  vm.runInContext(section, ctx);
  ctx.showTab('printers-tab');
  return { ctx, selects };
}

test('opening the tab loads status and keeps polling', () => {
  const { ctx } = openPrintersTab('x'.repeat(60));
  assert.ok(ctx.fetched.includes('/api/printers/status'));
  assert.deepEqual(ctx.timers.map((t) => t.fn), ['fetchPrinterStatus']);
});

test('switch lists fill without visiting another tab first', async () => {
  const { selects } = openPrintersTab('');
  await new Promise((r) => setImmediate(r));
  assert.match(selects['rule-tuya-elegoo-cc2'].innerHTML, /value="dev_3"/);
  assert.doesNotMatch(selects['rule-tuya-elegoo-cc2'].innerHTML, /dev_9/); // only on/off switches
});
