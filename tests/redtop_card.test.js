const test = require('node:test');
const assert = require('node:assert/strict');
const { model, uptime } = require('../static/js/redtop_card.js');

const NOW = new Date(2026, 11, 31, 14, 30).getTime();
const good = { state: 'online', checked_ago: 20, down_ago: null, numbers: { users: 31, uptime: '1w5d3h2m1s', ago: 30 } };

test('uptime', () => {
  assert.equal(uptime('1w5d3h2m1s'), '12 d 3 h');
  assert.equal(uptime('3h2m'), '3 h 2 min');
  assert.equal(uptime('45s'), '0 min');
  assert.equal(uptime(''), 'not known');
});

test('online', () => {
  assert.deepEqual(model(good, 5, false, NOW), { dot: 'on', text: 'Online', note: '', users: '31', uptime: '12 d 3 h', data: 'live' });
});

test('zero users is 0, a missing number is "not known"', () => {
  assert.equal(model({ ...good, numbers: { ...good.numbers, users: 0 } }, 0, false, NOW).users, '0');
  assert.equal(model({ ...good, numbers: { ...good.numbers, users: null } }, 0, false, NOW).users, 'not known');
  assert.equal(model({ ...good, numbers: null }, 0, false, NOW).users, '…');
  assert.equal(model({ ...good, state: 'unreachable', numbers: null }, 0, false, NOW).users, 'not known');
});

test('offline says since when, and the numbers are old', () => {
  const m = model({ ...good, state: 'unreachable', down_ago: 1500, numbers: { ...good.numbers, ago: 1800 } }, 0, false, NOW);
  assert.match(m.text, /^Cannot be reached since 2:05/);
  assert.match(m.note, /^Numbers are from 2:00/);
  assert.equal(m.dot, 'bad');
  assert.equal(m.data, 'stale');
});

test('a lost dashboard or a stopped check never says Online', () => {
  for (const m of [model(good, 60, true, NOW), model(good, 700, false, NOW)]) {
    assert.equal(m.text, 'Not known');
    assert.equal(m.data, 'stale');
    assert.match(m.note, /Last checked at 2:/);
  }
  assert.equal(model(null, 0, false, NOW).data, 'loading');
  assert.equal(model(null, 0, true, NOW).data, 'error');
});

test('home without internet, and a state this page does not know', () => {
  assert.match(model({ ...good, state: 'unknown' }, 0, false, NOW).text, /home has no internet/);
  assert.equal(model({ ...good, state: 'new' }, 0, false, NOW).dot, 'busy');
});
