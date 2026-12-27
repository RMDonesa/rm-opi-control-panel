/* Speak tab: "Monster voice" switch and the Monster group in Sounds.
   The switch only changes what is typed or said in the message box, never saved phrases or alerts. */
(function (root) {
  const PREFIX = 'monster_';

  function monsterOn(doc = root.document) {
    return !!doc.getElementById('tts-monster')?.checked;
  }

  // Request body for /api/speak and /api/phone_speak, with the effect added when the switch is on.
  function withMonster(body, on = monsterOn()) {
    return on ? { ...body, effect: 'monster' } : body;
  }

  // Sound files named monster_* get their own group; the rest stay as they were.
  function splitSounds(names) {
    return {
      monster: names.filter(n => n.startsWith(PREFIX)),
      other: names.filter(n => !n.startsWith(PREFIX)),
    };
  }

  function soundLabel(name) {
    return (name.startsWith(PREFIX) ? name.slice(PREFIX.length) : name).replace(/[_-]/g, ' ').toLowerCase();
  }

  const api = { monsterOn, withMonster, splitSounds, soundLabel };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else Object.assign(root, api);
})(typeof window !== 'undefined' ? window : globalThis);
