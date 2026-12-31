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
