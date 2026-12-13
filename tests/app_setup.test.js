// The setup window must pick the right store for the device, including iPads that claim to be Macs.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const ctx = { window: {}, document: { readyState: 'loading', addEventListener() {} } };
vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../static/js/app_setup.js'), 'utf8'), ctx);
const { detectDevice, LINKS } = ctx.window.AppSetup;

const MAC = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/18.0 Safari/605.1.15';
const CASES = [
  ['iPhone', 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)', 5, 'ios'],
  ['iPad (desktop user agent)', MAC, 5, 'ios'],
  ['Android', 'Mozilla/5.0 (Linux; Android 15; Pixel 9) Chrome/130', 5, 'android'],
  ['Mac', MAC, 0, 'computer'],
  ['Windows touch laptop', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)', 10, 'computer'],
];
for (const [name, userAgent, maxTouchPoints, want] of CASES) {
  test(`${name} -> ${want}`, () => assert.equal(detectDevice({ userAgent, maxTouchPoints }), want));
}

test('each phone gets its own store', () => {
  for (const app of Object.values(LINKS)) {
    assert.match(app.ios[1], /^https:\/\/apps\.apple\.com\//);
    assert.match(app.android[1], /^https:\/\/play\.google\.com\//);
    assert.doesNotMatch(app.computer[1], /apple\.com|play\.google/);
  }
});
