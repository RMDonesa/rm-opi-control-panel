const test = require('node:test');
const assert = require('node:assert/strict');
const { stateOf, paint } = require('../static/js/quick_controls.js');

const button = () => ({ setAttribute(k, v) { this[k] = v; } });
const row = () => ({ el: { dataset: {} }, on: button(), off: button(), note: {} });

test('only a real true or false counts as a state', () => {
  assert.deepEqual([true, false, null, undefined, 'true'].map(stateOf), ['on', 'off', 'unknown', 'unknown', 'unknown']);
});

test('lights exactly one button, or none without a state', () => {
  const lit = (state) => { const r = row(); paint(r, state); return [r.on['aria-pressed'], r.off['aria-pressed'], r.note.textContent]; };
  assert.deepEqual(lit('on'), ['true', 'false', '']);
  assert.deepEqual(lit('off'), ['false', 'true', '']);
  assert.deepEqual(lit('unknown'), ['false', 'false', 'No answer']);
  assert.deepEqual(lit('loading'), ['false', 'false', 'Checking…']);
});
