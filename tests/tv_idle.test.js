const test = require('node:test');
const assert = require('node:assert');
const { IDLE_MS, shouldIdle, driftPosition } = require('../static/js/tv_idle.js');

test('goes idle after 5 minutes without input', () => {
  assert.equal(IDLE_MS, 5 * 60 * 1000);
  assert.equal(shouldIdle(0, IDLE_MS - 1), false);
  assert.equal(shouldIdle(0, IDLE_MS), true);
});

test('drift stays on screen and never repeats back-to-back', () => {
  for (let step = 0; step < 40; step++) {
    const p = driftPosition(step);
    assert.ok(p.x >= 0 && p.x <= 100 && p.y >= 0 && p.y <= 100, `step ${step} in bounds`);
    const q = driftPosition(step + 1);
    assert.ok(p.x !== q.x || p.y !== q.y, `step ${step} moves`);
  }
  assert.deepEqual(driftPosition(-1), driftPosition(0));
});
