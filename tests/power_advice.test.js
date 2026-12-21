const test = require('node:test');
const assert = require('node:assert/strict');
const { formatMeta, formatFootnote } = require('../static/js/power_advice.js');

test('formatMeta formats daytime, off-grid, and night friendly badges', () => {
  assert.equal(formatMeta({ ready: true, daytime: true, level: 'good' }), 'Good sun');
  assert.equal(formatMeta({ ready: true, daytime: true, fading: true, level: 'caution' }), 'Sun fading');
  assert.equal(formatMeta({ ready: true, daytime: true, battery_full: true, level: 'caution' }), 'Battery full');
  assert.equal(formatMeta({ ready: true, daytime: true, fluctuating: true, level: 'caution' }), 'Shifting clouds');
  assert.equal(formatMeta({ ready: true, off_grid: true, daytime: false }), 'Backup power');
  assert.equal(formatMeta({ ready: true, daytime: false, night_excess_w: 1420 }), 'Good till 6 AM');
  assert.equal(formatMeta({ ready: true, daytime: false, night_excess_w: 120 }), 'Tight till 6 AM');
  assert.equal(formatMeta({ ready: true, daytime: false, night_excess_w: -280 }), 'Short of 6 AM');
  assert.equal(formatMeta({ ready: true, daytime: false, headline: 'Using electric grid until sunrise', night_excess_w: -900 }), 'On grid');
  assert.equal(formatMeta({ ready: false }), '');
});

test('formatFootnote gives plain-English day and night reminders', () => {
  const day = formatFootnote({ ready: true, daytime: true, history_days: 28 });
  assert.match(day, /3–5 PM/);
  assert.match(day, /battery charging/i);

  const night = formatFootnote({ ready: true, daytime: false, history_days: 30 });
  assert.match(night, /6 AM/);
});
