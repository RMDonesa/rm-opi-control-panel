/* Speak tab: voice effect picker and the Scary group in Sounds.
   An effect only changes what is typed or said in the message box, never saved phrases or alerts. */
(function (root) {
  const PREFIX = 'monster_';

  // The picked effect ('monster', 'ghost'...), or '' for the normal voice.
  function voiceEffect(doc = root.document) {
    return doc.querySelector('input[name="tts-effect"]:checked')?.value || '';
  }

  // Request body for /api/speak and /api/phone_speak, with the effect added when one is picked.
  function withEffect(body, effect = voiceEffect()) {
    return effect ? { ...body, effect } : body;
  }

  // Sound files named monster_* get their own group; the rest stay as they were.
  function splitSounds(names) {
    return {
      scary: names.filter(n => n.startsWith(PREFIX)),
      other: names.filter(n => !n.startsWith(PREFIX)),
    };
  }

  function soundLabel(name) {
    return (name.startsWith(PREFIX) ? name.slice(PREFIX.length) : name).replace(/[_-]/g, ' ').toLowerCase();
  }

  const api = { voiceEffect, withEffect, splitSounds, soundLabel };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else Object.assign(root, api);
})(typeof window !== 'undefined' ? window : globalThis);
