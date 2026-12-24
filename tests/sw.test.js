const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const ORIGIN = 'https://panel.test';

/** Loads static/sw.js with a small in-memory cache. */
function load(fetchFn) {
  const saved = new Map();
  const strip = (u) => u.split('?')[0];
  const cache = {
    match: async (r) => saved.get(r.url),
    put: async (r, res) => { saved.set(r.url, res); },
    keys: async (r) => [...saved.keys()].filter((u) => strip(u) === strip(r.url)).map((url) => ({ url })),
    delete: async (r) => saved.delete(r.url),
  };
  const on = {};
  const self = { location: { origin: ORIGIN }, addEventListener: (n, f) => { on[n] = f; }, skipWaiting() {}, clients: {} };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../static/sw.js'), 'utf8'),
    { self, URL, Promise, caches: { open: async () => cache, keys: async () => [] }, fetch: fetchFn });
  const get = (p, extra = {}) => {
    let answer;
    on.fetch({
      request: { url: ORIGIN + p, method: 'GET', mode: 'no-cors', headers: new Headers(extra.headers), ...extra.req },
      respondWith: (r) => { answer = r; },
    });
    return answer; // undefined = the browser handles it
  };
  return { get, saved };
}
const reply = (body, status = 200) => ({ status, body, clone() { return this; } });
const settle = () => new Promise((r) => setTimeout(r, 5));

test('pages, live data, logins and video are never touched', () => {
  const { get } = load(async () => reply('x'));
  for (const p of ['/api/glance', '/solar/live', '/logout', '/cctv/cam_49_low/index.m3u8', '/cctv/clips/f/x.mp4', '/static/sw.js']) {
    assert.equal(get(p), undefined, p);
  }
  assert.equal(get('/', { req: { mode: 'navigate' } }), undefined);
  assert.equal(get('/static/a.js', { req: { method: 'POST' } }), undefined);
  assert.equal(get('/static/a.mp3', { headers: { range: 'bytes=0-' } }), undefined);
});

test('a new ?v= is fetched and replaces the old copy', async () => {
  const { get, saved } = load(async (r) => reply(r.url));
  await get('/static/a.js?v=1');
  await get('/static/b.js?v=1');
  assert.match((await get('/static/a.js?v=2')).body, /v=2/);
  await settle();
  assert.deepEqual([...saved.keys()].sort(), [`${ORIGIN}/static/a.js?v=2`, `${ORIGIN}/static/b.js?v=1`]);
});

test('offline: saved files still load, unknown ones fail', async () => {
  let online = true;
  const { get } = load(async (r) => { if (!online) throw new Error('offline'); return reply(r.url); });
  await get('/static/a.js?v=1');
  await settle();
  online = false;
  assert.match((await get('/static/a.js?v=1')).body, /a\.js/);
  await assert.rejects(get('/static/new.js'));
});

test('errors are not saved', async () => {
  const { get, saved } = load(async () => reply('no', 404));
  await get('/static/a.js');
  await settle();
  assert.equal(saved.size, 0);
});
