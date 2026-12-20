const test = require('node:test');
const assert = require('node:assert/strict');
const { formatMeta, formatFootnote } = require('../static/js/power_advice.js');

test('formatMeta formats daytime remaining solar kWh', () => {
  assert.equal(formatMeta({ ready: true, daytime: true, remaining_kwh: 12.4 }), '~12.4 kWh solar left');
});

test('formatMeta formats off-grid and night states', () => {
  assert.equal(formatMeta({ ready: true, off_grid: true, daytime: false }), 'Off-grid est.');
  assert.equal(formatMeta({ ready: true, off_grid: false, daytime: false }), 'Estimate');
  assert.equal(formatMeta({ ready: false }), '');
});

test('formatFootnote names history days when present and clear-sky fallback when empty', () => {
  const withHist = formatFootnote({ history_days: 28 });
  assert.match(withHist, /28-day solar history/);
  assert.match(withHist, /3–5 PM decline/);

  const fallback = formatFootnote({ history_days: 0 });
  assert.match(fallback, /clear-sky solar curve/);
});
