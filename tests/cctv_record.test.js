const test = require('node:test');
const assert = require('node:assert/strict');
const m = require('../static/js/cctv_record.js');

const FILE = '2026-12-24/cam_49_101500_manual.mp4';
const state = (over) => ({ ok: true, cap: 600, at: 10000, cams: { cam_49: { elapsed: 40, file: FILE } }, last: {}, ...over });

test('timeText', () => {
  assert.equal(m.timeText(0), '0:00');
  assert.equal(m.timeText(65.9), '1:05');
  assert.equal(m.timeText(600), '10:00');
});

test('viewOf: timer runs on between answers and never passes the cap', () => {
  assert.deepEqual(m.viewOf('cam_49', state(), '', 12000), { mode: 'rec', text: '0:42', stale: false });
  assert.equal(m.viewOf('cam_49', state(), '', 9e9).text, '10:00');
  assert.equal(m.viewOf('cam_54', state(), '', 12000).mode, 'idle');
});

test('viewOf: a tap under way wins, a silent NAS is marked', () => {
  assert.deepEqual(m.viewOf('cam_54', state(), 'start', 12000), { mode: 'busy', text: 'Starting…', stale: false });
  assert.equal(m.viewOf('cam_49', state(), 'stop', 12000).text, 'Saving…');
  assert.deepEqual(m.viewOf('cam_49', state({ ok: false }), '', 12000), { mode: 'rec', text: '0:42 ?', stale: true });
});

test('endedOf: only recordings seen running here are announced', () => {
  const next = { cams: {}, last: { cam_49: { ok: true, file: FILE }, cam_54: { ok: true, file: 'x' } } };
  assert.deepEqual(m.endedOf(state(), next), [{ cam: 'cam_49', ok: true, file: FILE }]);
  assert.deepEqual(m.endedOf(state(), state()), []);
  assert.deepEqual(m.endedOf(state(), { cams: {}, last: {} }), []);
});
