// Any hotspot guest chooses their own DHCP hostname, so the Enroll tab must show it as plain text.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const src = fs.readFileSync(path.join(__dirname, '../static/js/scripts.js'), 'utf8');
const fn = (name) => (src.match(new RegExp(`^function ${name}\\([\\s\\S]*?^}`, 'm')) || [''])[0];

const EVIL = `<img src=x onerror=alert(1)>"' onfocus=alert(2) x='\\');alert(3);//&#39;`;
const MAC = 'AA:BB:CC:DD:EE:FF';

function setup({ typed = '', reply } = {}) {
  const els = {};
  const el = () => ({ innerHTML: '', classList: { add() {}, remove() {} } });
  const ctx = {
    document: {
      querySelector: () => ({ value: typed }),
      getElementById: (id) => (els[id] ||= el()),
    },
    confirm: () => true,
    alert() {},
    hotspotScanInterval: null,
    stopLocalEnrollCountdown() {},
    pollHotspotEnrollCandidates() {},
    fetch: (url, opts) => { ctx.sent = JSON.parse(opts.body); return reply ? Promise.resolve({ json: () => reply }) : new Promise(() => {}); },
  };
  vm.createContext(ctx);
  vm.runInContext(['escapeHtml', 'renderEnrollRow', 'confirmHotspotEnroll'].map(fn).join('\n'), ctx);
  return { ctx, els };
}

const device = (hostname) => ({ mac: MAC, ip: '10.0.0.9', hostname, vendor: 'Unknown', ago_seconds: 1 });
const unescape = (s) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&');

test('a hostile hostname adds no tags or attributes to the row', () => {
  const { ctx } = setup();
  const html = ctx.renderEnrollRow(device(EVIL), false);
  const shape = (h) => h.replace(/"[^"]*"/g, '""').match(/<[^>]*>/g);
  assert.deepEqual(shape(html), shape(ctx.renderEnrollRow(device('Plug'), false)));
  assert.doesNotMatch(html, /<img/);
});

test('the button code never contains the hostname, which still arrives unchanged', () => {
  const { ctx } = setup();
  const html = ctx.renderEnrollRow(device(EVIL), true);
  assert.equal(html.match(/onclick="([^"]*)"/)[1], 'confirmHotspotEnroll(this.dataset.mac, this.dataset.name)');
  assert.equal(unescape(html.match(/data-name="([^"]*)"/)[1]), EVIL);
});

test('text already typed in the name box survives a refresh, quotes included', () => {
  const { ctx } = setup({ typed: 'Rey\'s 15" <TV>' });
  const html = ctx.renderEnrollRow(device('Plug'), false);
  assert.equal(unescape(html.match(/ value="([^"]*)"/)[1]), 'Rey\'s 15" <TV>');
});

test('status messages are escaped and the router gets the real name', async () => {
  const pending = setup();
  pending.ctx.confirmHotspotEnroll(MAC, EVIL);
  assert.equal(pending.ctx.sent.device_name, EVIL);
  assert.doesNotMatch(pending.els['scanned-devices-list'].innerHTML, /<img/);

  const done = setup({ reply: { status: 'enrolled', mac: MAC, ip: '10.0.100.50' } });
  done.ctx.confirmHotspotEnroll(MAC, EVIL);
  await new Promise((r) => setTimeout(r, 10));
  assert.match(done.els['enroll-last-result'].innerHTML, /Device Enrolled/);
  assert.doesNotMatch(done.els['enroll-last-result'].innerHTML, /<img/);
});
