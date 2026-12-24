const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '../templates/index.html'), 'utf8');
const src = html.match(/<script>((?:(?!<\/script>)[\s\S])*?function onGoogleSignIn[\s\S]*?)<\/script>/)[1];

function page(readyState) {
  const err = { textContent: '', hidden: true, classList: { remove: () => { err.hidden = false; } } };
  const waiting = [];
  const loaded = [];
  const ctx = vm.createContext({
    document: { readyState, getElementById: () => err, addEventListener: (n, f) => { if (n === 'DOMContentLoaded') waiting.push(f); } },
  });
  ctx.window = { addEventListener: (n, f) => { if (n === 'load') loaded.push(f); } };
  vm.runInContext(src, ctx);
  return { ctx, err, ready: () => waiting.splice(0).forEach((f) => f()), load: () => loaded.splice(0).forEach((f) => f()) };
}

test('the callback Google looks up exists before Google\'s script', () => {
  assert.match(html, /data-callback="onGoogleSignIn"/);
  assert.ok(html.indexOf('function onGoogleSignIn') < html.indexOf('accounts.google.com/gsi/client'));
});

test('passes the sign-in straight on when the panel is ready', () => {
  const p = page('complete');
  const got = [];
  p.ctx.handleGoogleAuthResponse = (r) => got.push(r);
  p.ctx.onGoogleSignIn('A');
  assert.deepEqual(got, ['A']);
});

test('an early sign-in waits, then arrives once', () => {
  const p = page('loading');
  const got = [];
  p.ctx.onGoogleSignIn('A');
  p.ctx.handleGoogleAuthResponse = (r) => got.push(r);
  assert.deepEqual(got, []);
  p.ready();
  p.load();
  assert.deepEqual(got, ['A']);
});

test('just after DOMContentLoaded it still ends, at load', () => {
  const p = page('interactive');
  p.ctx.onGoogleSignIn('A');
  p.load();
  assert.equal(p.err.hidden, false);
});

test('says so when the panel code never loaded', () => {
  const p = page('complete');
  p.ctx.onGoogleSignIn('A');
  assert.equal(p.err.hidden, false);
  assert.match(p.err.textContent, /Reload/);
});
