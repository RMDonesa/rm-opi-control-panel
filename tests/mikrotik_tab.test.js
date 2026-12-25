const test = require('node:test');
const assert = require('node:assert/strict');
const m = require('../static/js/mikrotik_tab.js');

test('level turns amber then red, and stays blank when not known', () => {
  assert.equal(m.level('temp', 52), 'ok');
  assert.equal(m.level('temp', 75), 'warn');
  assert.equal(m.level('cpu', 95), 'bad');
  assert.equal(m.level('cpu', 0), 'ok');
  assert.equal(m.level('temp', null), '');
});

test('uptime reads the RouterOS format', () => {
  assert.equal(m.uptime('1w5d3h2m1s'), 'up 12 days');
  assert.equal(m.uptime('1d2s'), 'up 1 day');
  assert.equal(m.uptime('3h2m'), 'up 3 hours');
  assert.equal(m.uptime('2m10s'), 'up 2 minutes');
  assert.equal(m.uptime('45s'), 'up 0 minutes');
  assert.equal(m.uptime(''), '');
});

test('size and speed', () => {
  assert.equal(m.size(620 * 2 ** 20), '620 MB');
  assert.equal(m.size(1.5 * 2 ** 30), '1.5 GB');
  assert.equal(m.speed(12345678), '12.3 Mbps');
  assert.equal(m.speed(0), '0 kbps');
  assert.equal(m.speed(null), '--');
});

test('latest backup ignores other files that change daily', () => {
  const files = [{ name: 'codes.json', timestamp: 9 }, { name: 'a.rsc', timestamp: 3 }, { name: 'b.backup', timestamp: 5 }];
  assert.equal(m.latestBackup(files).name, 'b.backup');
  assert.equal(m.latestBackup([files[0]]), null);
});
