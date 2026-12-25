const test = require('node:test');
const assert = require('node:assert');
const { moveFocus, solarView, ispView, camLabel, adviceView } = require('../static/js/tv.js');

test('arrow keys move focus on a grid without wrapping', () => {
  // 3 columns, 7 tiles: rows [0 1 2] [3 4 5] [6]
  assert.equal(moveFocus(0, 'ArrowRight', 3, 7), 1);
  assert.equal(moveFocus(2, 'ArrowRight', 3, 7), 2);
  assert.equal(moveFocus(0, 'ArrowLeft', 3, 7), 0);
  assert.equal(moveFocus(1, 'ArrowDown', 3, 7), 4);
  assert.equal(moveFocus(4, 'ArrowDown', 3, 7), 6); // short last row: clamp to last tile
  assert.equal(moveFocus(6, 'ArrowDown', 3, 7), 6);
  assert.equal(moveFocus(4, 'ArrowUp', 3, 7), 1);
  assert.equal(moveFocus(1, 'ArrowUp', 3, 7), 1);
  assert.equal(moveFocus(3, 'Enter', 3, 7), 3);
});

const live = { pv: 2100.4, load: 850, soc: 76, grid_v: 228.7, time_left: '3h 10m', estimate_label: 'until 100%', last_updated: 'Dec 16, 02:00 PM' };

test('solar view: ok, then stale when the timestamp has not moved for over 3 minutes', () => {
  const t0 = 1_000_000;
  let v = solarView(live, null, t0);
  assert.equal(v.state, 'ok');
  assert.equal(v.pv, '2,100 W');
  assert.equal(v.load, '850 W');
  assert.equal(v.soc, 76);
  assert.equal(v.gridUp, true);
  assert.equal(v.estimate, '3h 10m until 100%');
  v = solarView(live, v.tracker, t0 + 170_000);
  assert.equal(v.state, 'ok');
  v = solarView(live, v.tracker, t0 + 181_000);
  assert.equal(v.state, 'stale');
  v = solarView({ ...live, last_updated: 'Dec 16, 02:04 PM' }, v.tracker, t0 + 190_000);
  assert.equal(v.state, 'ok');
});

test('solar view: empty payload and grid down', () => {
  assert.equal(solarView({}, null, 0).state, 'empty');
  assert.equal(solarView(null, null, 0).state, 'empty');
  assert.equal(solarView({ ...live, grid_v: 0 }, null, 0).gridUp, false);
});

test('ISP view lists the three lines in order', () => {
  assert.deepEqual(ispView({ PLDT: 'online', DITO: 'offline' }), [
    { name: 'PLDT', up: true }, { name: 'DITO', up: false }, { name: 'Converge', up: false },
  ]);
  assert.deepEqual(ispView(null).map(x => x.up), [false, false, false]);
});

test('camera label uses the name, or a number while the name is unknown', () => {
  const cams = [{ id: 'cam_49', name: '' }, { id: 'cam_93', name: 'Garden' }];
  assert.equal(camLabel(cams, 0), 'Camera 1 of 2');
  assert.equal(camLabel(cams, 1), 'Garden · 2 of 2');
});

test('advice shows the headline, and nothing when it is missing or the data is old', () => {
  const a = { ready: true, level: 'good', headline: 'Okay to run Laundry' };
  assert.deepEqual(adviceView(a, 'ok'), { text: 'Okay to run Laundry', level: 'good' });
  assert.equal(adviceView({ ...a, level: 'odd' }, 'ok').level, 'caution');
  assert.equal(adviceView(a, 'stale').text, '');
  assert.equal(adviceView({ ...a, ready: false }, 'ok').text, '');
  assert.equal(adviceView(undefined, 'ok').text, '');
});
