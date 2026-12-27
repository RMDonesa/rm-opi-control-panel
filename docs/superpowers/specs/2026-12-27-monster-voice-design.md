# Monster voice and sounds (approved in chat 2026-12-27)

**Why:** scare the user's niece through the Pi speaker, as easily as using TTS.

**What:** a "Monster voice" switch on the Speak tab (typed or mic text, Pi speaker or this device),
and five generated sounds (growl, roar, evil laugh, creaky door, footsteps) in a "Monster" group.

**Rules**
- The switch is off on every page load; the main button says "monster" while it is on.
- Only `/api/speak` and `/api/phone_speak` with `effect: "monster"` use it. Alerts, saved phrases
  and all other `say()` calls never do.
- The normal volume setting applies; a limiter prevents blasts.
- If the effect cannot be made, nothing plays: a plain voice would spoil it.
- Sounds are generated, so no copyright issue. A `monster_*.mp3` in `audio/sounds/` joins the group.

**Approaches:** (1) sounds only: no new code, but cannot say a name. (2) voice and sounds with the
ffmpeg already in the container: picked. (3) a paid monster voice service: new key and cost, rejected.

**Parts:** `monster_voice.py` (ffmpeg filter), `static/js/tts_monster.js` (switch),
`scripts/make_monster_sounds.py` (one-time generator, runs on the Mac).

## Update, same day: louder, more effects
- The Pi speaker plays little below about 350 Hz, so deep effects were 4-15 dB too quiet there with the
  volume already at 100%. `LOUD` in `monster_voice.py` and `master()` in the generator move the energy up.
- The switch became a picker: Normal, Monster, Demon, Ghost, Whisper, Robot, Chipmunk.
- New sounds: heartbeat, knocking, ghost wail, wolf howl, thunder. The group is now called "Scary".
