const test = require('node:test');
const assert = require('node:assert');
const TG = require('../static/js/tab_groups.js');

test('companion tabs resolve to their group button', () => {
  assert.strictEqual(TG.resolve('james-watt-tab'), 'info-tab');
  assert.strictEqual(TG.resolve('tiny-tuya'), 'relay-control-tab');
  assert.strictEqual(TG.resolve('fan-settings'), 'settings-tab');
  assert.strictEqual(TG.resolve('alerts-tab'), 'settings-tab');
  assert.strictEqual(TG.resolve('solar-tab'), 'solar-tab');
});

test('relays come before Tuya in Power controls', () => {
  assert.deepStrictEqual(TG.members('tiny-tuya'), ['relay-control-tab', 'tiny-tuya']);
});

test('only allowed members are shown', () => {
  const allowed = new Set(['james-watt-tab']);
  const fn = id => allowed.has(id);
  assert.deepStrictEqual(TG.visibleMembers('info-tab', fn), ['james-watt-tab']);
  assert.ok(TG.anyAllowed('info-tab', fn));
  assert.ok(!TG.anyAllowed('relay-control-tab', fn));
});
