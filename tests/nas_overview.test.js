const test = require('node:test');
const assert = require('node:assert/strict');
const m = require('../static/js/nas_overview.js');

test('level turns amber then red, and stays blank when not known', () => {
  assert.equal(m.level('cpuTemp', 69), 'ok');
  assert.equal(m.level('cpuTemp', 80), 'warn');
  assert.equal(m.level('storage', 90), 'bad');
  assert.equal(m.level('cpu', null), '');
  assert.equal(m.level('cpu', 0), 'ok');
});

test('service summary names what is down, and never says OK when unsure', () => {
  const s = (name, state) => ({ name, state });
  assert.deepEqual(m.serviceSummary([s('A', 'on')]), { text: 'All main OK', state: 'ok' });
  assert.equal(m.serviceSummary([s('A', 'off'), s('B', 'off'), s('C', 'on')]).text, 'A and B down');
  assert.equal(m.serviceSummary([s('A', 'off'), s('B', 'off'), s('C', 'off')]).text, '3 down');
  assert.equal(m.serviceSummary([s('A', 'on'), s('T', 'unknown')]).state, 'warn');
});

test('container summary', () => {
  const list = ['on', 'on', 'off', 'warn'].map((state) => ({ state }));
  assert.equal(m.containerSummary(list), '1 needs attention · 2 on · 1 off');
  assert.equal(m.containerSummary(null), 'No answer from Docker');
});

test('size and uptime', () => {
  assert.equal(m.size(5.09e12), '5.1 TB');
  assert.equal(m.size(5.04e11), '504 GB');
  assert.equal(m.uptime(1423470), 'up 16 days');
  assert.equal(m.uptime(3700), 'up 1 hour');
  assert.equal(m.uptime(null), '');
});
