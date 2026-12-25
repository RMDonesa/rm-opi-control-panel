const test = require('node:test');
const assert = require('node:assert');
const { VIEWS, firstView, pageOf, validCams } = require('../static/js/cctv_views.js');
const IDS = ['a', 'b', 'c', 'd', 'e'];

test('All shows every camera on one page', () => {
  assert.deepStrictEqual(pageOf(IDS, 'all', 3), { ids: IDS, page: 0, pages: 1 });
});

test('pages split in order and the last one can be short', () => {
  assert.deepStrictEqual(pageOf(IDS, '2', 0), { ids: ['a', 'b'], page: 0, pages: 3 });
  assert.deepStrictEqual(pageOf(IDS, '4', 1), { ids: ['e'], page: 1, pages: 2 });
  assert.deepStrictEqual(pageOf(IDS, '6', 0), { ids: IDS, page: 0, pages: 1 });
});

test('a page past the end or before the start is clamped, and no cameras is safe', () => {
  assert.strictEqual(pageOf(IDS, '2', 9).page, 2);
  assert.strictEqual(pageOf(IDS, '2', -1).page, 0);
  for (const v of VIEWS) assert.deepStrictEqual(pageOf([], v, 0), { ids: [], page: 0, pages: 1 });
});

test('only real camera ids are kept', () => {
  assert.deepStrictEqual(validCams([{ id: 'cam_49', name: 'Gate', ip: 'x' }, { id: '"><img>' }, null, { id: 'cam_5' }]),
    [{ id: 'cam_49', name: 'Gate' }, { id: 'cam_5', name: '' }]);
  assert.deepStrictEqual(validCams({}), []);
});

test('lite mode starts with 2 cameras, but a saved choice always wins', () => {
  assert.strictEqual(firstView(null, true), '2');
  assert.strictEqual(firstView(null, false), 'all');
  assert.strictEqual(firstView('all', true), 'all');
  assert.strictEqual(firstView('4', true), '4');
  assert.strictEqual(firstView('99', true), '2');
});
