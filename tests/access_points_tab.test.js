const test = require('node:test');
const assert = require('node:assert/strict');
const m = require('../static/js/access_points_tab.js');

test('signal has a word and a colour, and nothing for wired devices', () => {
  assert.deepEqual(m.signal(-54), { text: 'Strong -54 dBm', level: 'ok' });
  assert.equal(m.signal(-74).level, 'warn');
  assert.equal(m.signal(-90).level, 'bad');
  assert.equal(m.signal(null).text, '');
});

test('named devices come first, the rest by address', () => {
  const users = [{ name: '', ip: '192.0.2.10' }, { name: 'TV', ip: '192.0.2.3' }, { name: '', ip: '192.0.2.9' }, { name: 'Phone', ip: '192.0.2.4' }];
  assert.deepEqual(m.sortUsers(users).map((u) => u.name || u.ip), ['Phone', 'TV', '192.0.2.9', '192.0.2.10']);
});

test('each failure says what to do', () => {
  assert.match(m.failText('setup'), /RUIJIE_PASSWORD/);
  assert.match(m.failText('password'), /refused/);
  assert.match(m.failText(undefined), /dashboard/);
});

test('the other access point is called better only from 10 dB', () => {
  const user = (signal, other) => ({ signal, elsewhere: { name: 'Outside', signal: other, age: 7200, readings: 3 } });
  assert.deepEqual(m.compare(user(-78, -58)), { better: true, text: 'Outside: -58 dBm, 2 h ago' });
  assert.equal(m.compare(user(-60, -55)).better, false);
  assert.equal(m.compare({ signal: -60 }), null);
});

test('restarting the main access point has its own warning', () => {
  const ap = { name: 'A', users: [{}], main: false };
  assert.match(m.confirmText('restart', ap), /1 connected device will/);
  assert.doesNotMatch(m.confirmText('restart', ap), /MAIN/);
  assert.match(m.confirmText('restart', { ...ap, main: true }), /MAIN/);
});

test('one lucky reading is not called better, and the average here counts', () => {
  const e = { name: 'Outside', signal: -55, age: 60, readings: 2 };
  assert.equal(m.compare({ signal: -80, elsewhere: e }).better, false);
  assert.equal(m.compare({ signal: -80, average: -60, elsewhere: { ...e, readings: 6 } }).better, false);
});

test('the summary lists only devices that are better elsewhere, biggest gain first', () => {
  const u = (name, signal, other) => ({ name, signal, average: signal, elsewhere: other && { name: 'O', signal: other, age: 60, readings: 6 } });
  const aps = [{ users: [u('a', -70, -58), u('b', -60, -58), u('c', -50)] }, { users: [u('d', -85, -55)] }];
  assert.deepEqual(m.betterElsewhere(aps).map((x) => x.name), ['d', 'a']);
});
