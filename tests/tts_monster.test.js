const test = require('node:test');
const assert = require('node:assert/strict');
const { monsterOn, withMonster, splitSounds, soundLabel } = require('../static/js/tts_monster.js');

test('the effect is only sent while the switch is on', () => {
  assert.deepEqual(withMonster({ text: 'hi' }, false), { text: 'hi' });
  assert.deepEqual(withMonster({ text: 'hi' }, true), { text: 'hi', effect: 'monster' });
});

test('a missing switch counts as off', () => {
  assert.equal(monsterOn({ getElementById: () => null }), false);
  assert.equal(monsterOn({ getElementById: () => ({ checked: true }) }), true);
});

test('monster sounds are grouped and lose their prefix', () => {
  assert.deepEqual(splitSounds(['meow-meow', 'monster_growl']), { monster: ['monster_growl'], other: ['meow-meow'] });
  assert.equal(soundLabel('monster_creaky_door'), 'creaky door');
  assert.equal(soundLabel('No-This_is'), 'no this is');
});
