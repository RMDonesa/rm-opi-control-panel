"""Text-to-Speech synthesis helper using edge-tts with gTTS fallback."""

import asyncio
import io
import logging
import os

logger = logging.getLogger(__name__)

DEFAULT_VOICE = "en-US-AvaMultilingualNeural"

# Curated neural voices suited for English, Taglish, and Tagalog announcements.
TTS_VOICES = [
    {"id": "en-US-AvaMultilingualNeural", "label": "Ava — Warm Female (English / Taglish)", "group": "multilingual"},
    {"id": "en-US-AndrewMultilingualNeural", "label": "Andrew — Warm Male (English / Taglish)", "group": "multilingual"},
    {"id": "en-US-EmmaMultilingualNeural", "label": "Emma — Friendly Female (English / Taglish)", "group": "multilingual"},
    {"id": "en-US-BrianMultilingualNeural", "label": "Brian — Calm Male (English / Taglish)", "group": "multilingual"},
    {"id": "fil-PH-BlessicaNeural", "label": "Blessica — Filipino Female (Tagalog)", "group": "filipino"},
    {"id": "fil-PH-AngeloNeural", "label": "Angelo — Filipino Male (Tagalog)", "group": "filipino"},
]

ALLOWED_VOICES = {v["id"] for v in TTS_VOICES}


def resolve_voice(voice=None):
    """Return a validated voice ID from the allowlist, falling back to DEFAULT_VOICE."""
    if isinstance(voice, str) and voice.strip() in ALLOWED_VOICES:
        return voice.strip()
    return DEFAULT_VOICE


async def _edge_tts_bytes_async(text, voice, rate):
    import edge_tts

    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    buf = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk.get("type") == "audio" and chunk.get("data"):
            buf.write(chunk["data"])
    return buf.getvalue()


def _run_edge_tts(text, voice, rate, timeout=12):
    async def _timed():
        return await asyncio.wait_for(_edge_tts_bytes_async(text, voice, rate), timeout=timeout)

    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(_timed())
    finally:
        loop.close()


def _run_gtts(text, voice):
    from gtts import gTTS

    lang = "tl" if voice.startswith("fil-") else "en"
    buf = io.BytesIO()
    gTTS(text=text, lang=lang, tld="com").write_to_fp(buf)
    return buf.getvalue()


def synthesize_mp3_bytes(text, voice=None, rate="+0%", timeout=12):
    """Synthesize text to MP3 bytes using edge-tts, falling back to gTTS on failure."""
    clean_text = (text or "").strip()
    if not clean_text:
        raise ValueError("No text provided for TTS")

    selected_voice = resolve_voice(voice)

    try:
        audio = _run_edge_tts(clean_text, selected_voice, rate=rate, timeout=timeout)
        if audio:
            return audio
    except Exception as exc:
        logger.warning("[TTS] edge-tts failed (%s), falling back to gTTS: %s", selected_voice, exc)

    audio = _run_gtts(clean_text, selected_voice)
    if not audio:
        raise RuntimeError("TTS synthesis returned empty audio")
    return audio


def synthesize_to_file(text, out_path, voice=None, rate="+0%", timeout=12):
    """Synthesize text to an MP3 file on disk. Returns True on success."""
    audio = synthesize_mp3_bytes(text, voice=voice, rate=rate, timeout=timeout)
    tmp_path = f"{out_path}.tmp"
    with open(tmp_path, "wb") as f:
        f.write(audio)
    os.replace(tmp_path, out_path)
    return True
