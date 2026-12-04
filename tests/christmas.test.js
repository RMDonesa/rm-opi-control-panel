const test = require('node:test');
const assert = require('node:assert');
const { inSeason, flakeCount, isAlarmText } = require('../static/js/christmas.js');

test('season runs Dec 1 to Jan 6', () => {
  assert.equal(inSeason(new Date(2026, 10, 30)), false);
  assert.equal(inSeason(new Date(2026, 11, 1)), true);
  assert.equal(inSeason(new Date(2026, 11, 31)), true);
  assert.equal(inSeason(new Date(2027, 0, 6, 23, 59)), true);
  assert.equal(inSeason(new Date(2027, 0, 7)), false);
});

test('fewer flakes on phones', () => {
  assert.equal(flakeCount(375), 35);
  assert.equal(flakeCount(1280), 80);
});

test('alarm text detection', () => {
  assert.equal(isAlarmText('ACTIVE / BLARING'), true);
  assert.equal(isAlarmText('IDLE / STANDBY'), false);
});
