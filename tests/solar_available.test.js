const test = require('node:test');
const assert = require('node:assert');

const els = [];
globalThis.document = {
  querySelectorAll: () => els,
  createElement: () => ({ textContent: '' }),
};
const { text, render } = require('../static/js/solar_available.js');

const base = { w: 4800, low: 3900, high: 5600, spare: 3900, basis: 'both' };

test('wording', () => {
  assert.deepStrictEqual(text(base), {
    main: 'Limited: battery full',
    detail: 'Could give ~4.8 kW (3.9–5.6) · ~3.9 kW spare',
  });
});

test('little spare', () => {
  assert.strictEqual(text({ ...base, spare: 299 }).detail, 'Could give ~4.8 kW (3.9–5.6) · little spare');
});

test('weather basis', () => {
  assert.ok(text({ ...base, basis: 'weather' }).detail.endsWith(' · rough, from weather'));
});

test('null and invalid numbers', () => {
  assert.strictEqual(text(null), null);
  assert.strictEqual(text(undefined), null);
  assert.strictEqual(text({ ...base, w: NaN }), null);
  assert.strictEqual(text({ ...base, low: null }), null);
  assert.strictEqual(text({ ...base, spare: undefined }), null);
});

test('render shows, then hides on null', () => {
  const el = { hidden: true, textContent: '', kids: [], append(...k) { this.kids = k; } };
  els.push(el);
  render(base);
  assert.strictEqual(el.hidden, false);
  assert.strictEqual(el.kids[0].textContent, 'Limited: battery full');
  render(null);
  assert.strictEqual(el.hidden, true);
  assert.strictEqual(el.textContent, '');
});
