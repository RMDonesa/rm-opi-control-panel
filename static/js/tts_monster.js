/* Speak tab: voice effect picker and the Scary and Sound Effects groups in Sounds.
   An effect only changes what is typed or said in the message box, never saved phrases or alerts. */
(function (root) {
  const SCARY = /^monster_/i;
  const EFFECTS = /^sounds?_/i; // sounds_ (or sound_)

  // The picked effect ('monster', 'ghost'...), or '' for the normal voice.
  function voiceEffect(doc = root.document) {
    return doc.querySelector('input[name="tts-effect"]:checked')?.value || '';
  }

  // Request body for /api/speak and /api/phone_speak, with the effect added when one is picked.
  function withEffect(body, effect = voiceEffect()) {
    return effect ? { ...body, effect } : body;
  }

  // Sound files named monster_* and sounds_* get their own groups; the rest stay as they were.
  function splitSounds(names) {
    return {
      scary: names.filter(n => SCARY.test(n)),
      effects: names.filter(n => EFFECTS.test(n)),
      other: names.filter(n => !SCARY.test(n) && !EFFECTS.test(n)),
    };
  }

  function soundLabel(name) {
    return name.replace(SCARY, '').replace(EFFECTS, '').replace(/[_-]/g, ' ').toLowerCase();
  }

  const api = { voiceEffect, withEffect, splitSounds, soundLabel };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else Object.assign(root, api);
})(typeof window !== 'undefined' ? window : globalThis);
