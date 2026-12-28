const test = require('node:test');
const assert = require('node:assert/strict');
const { voiceEffect, withEffect, splitSounds, soundLabel } = require('../static/js/tts_monster.js');

test('the effect is only sent when one is picked', () => {
  assert.deepEqual(withEffect({ text: 'hi' }, ''), { text: 'hi' });
  assert.deepEqual(withEffect({ text: 'hi' }, 'monster'), { text: 'hi', effect: 'monster' });
});

test('a missing picker counts as normal', () => {
  assert.equal(voiceEffect({ querySelector: () => null }), '');
  assert.equal(voiceEffect({ querySelector: () => ({ value: 'ghost' }) }), 'ghost');
});

test('monster and sounds files are grouped and lose their prefix', () => {
  assert.deepEqual(splitSounds(['meow-meow', 'monster_growl', 'sounds_door_bell', 'soundcheck']),
    { scary: ['monster_growl'], effects: ['sounds_door_bell'], other: ['meow-meow', 'soundcheck'] });
  assert.equal(soundLabel('sounds_door_bell'), 'door bell');
  assert.equal(soundLabel('monster_creaky_door'), 'creaky door');
  assert.equal(soundLabel('No-This_is'), 'no this is');
});
