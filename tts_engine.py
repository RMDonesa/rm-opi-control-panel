"""Text-to-Speech synthesis helper using edge-tts with disk cache and gTTS fallback."""

import asyncio
import hashlib
import io
import logging
import os
import re
import tempfile
import threading
import time

logger = logging.getLogger(__name__)

DEFAULT_VOICE = "en-US-AvaMultilingualNeural"
DEFAULT_RATE = "+0%"
MAX_CACHE_FILES = 200
GTTS_TIMEOUT = 10                                 # seconds; gTTS waits forever without one
PREWARM_ROUNDS, PREWARM_RETRY_SECS = 10, 120      # the Pi uplink is slow, so one timeout must not end the job

# Curated neural voices suited for English, Taglish, and Tagalog announcements.
# This is the only voice list: the page dropdowns are rendered from it (index.html `voice_options`).
TTS_VOICE_GROUPS = [
    ("multilingual", "Multilingual (English + Taglish)"),
    ("ph_english", "Philippine English"),
    ("filipino", "Filipino (Tagalog)"),
    ("english", "English only"),
]

TTS_VOICES = [
    {"id": "en-US-AvaMultilingualNeural", "label": "Ava — Warm Female (English / Taglish)", "short": "Ava — Warm Female", "group": "multilingual"},
    {"id": "en-US-AndrewMultilingualNeural", "label": "Andrew — Warm Male (English / Taglish)", "short": "Andrew — Warm Male", "group": "multilingual"},
    {"id": "en-US-EmmaMultilingualNeural", "label": "Emma — Friendly Female (English / Taglish)", "short": "Emma — Friendly Female", "group": "multilingual"},
    {"id": "en-US-BrianMultilingualNeural", "label": "Brian — Calm Male (English / Taglish)", "short": "Brian — Calm Male", "group": "multilingual"},
    {"id": "en-AU-WilliamMultilingualNeural", "label": "William — Friendly Male, Australian (English / Taglish)", "short": "William — Friendly Male (AU)", "group": "multilingual"},
    {"id": "en-PH-RosaNeural", "label": "Rosa — Filipino-English Female", "short": "Rosa — Filipino-English Female", "group": "ph_english"},
    {"id": "en-PH-JamesNeural", "label": "James — Filipino-English Male", "short": "James — Filipino-English Male", "group": "ph_english"},
    {"id": "fil-PH-BlessicaNeural", "label": "Blessica — Filipino Female (Tagalog)", "short": "Blessica — Filipino Female", "group": "filipino"},
    {"id": "fil-PH-AngeloNeural", "label": "Angelo — Filipino Male (Tagalog)", "short": "Angelo — Filipino Male", "group": "filipino"},
    {"id": "en-US-JennyNeural", "label": "Jenny — Calm Female (English)", "short": "Jenny — Calm Female", "group": "english"},
    {"id": "en-US-AriaNeural", "label": "Aria — Clear Newsreader Female (English)", "short": "Aria — Newsreader Female", "group": "english"},
    {"id": "en-US-ChristopherNeural", "label": "Christopher — Firm Male, good for alarms (English)", "short": "Christopher — Firm Male", "group": "english"},
    {"id": "en-US-GuyNeural", "label": "Guy — Energetic Male (English)", "short": "Guy — Energetic Male", "group": "english"},
    {"id": "en-US-RogerNeural", "label": "Roger — Lively Male (English)", "short": "Roger — Lively Male", "group": "english"},
]

ALLOWED_VOICES = {v["id"] for v in TTS_VOICES}

# Static alerts and lead-in prefixes pre-warmed into disk cache for instant (and offline) playback.
PREWARM_PHRASES = [
    "All internet connections are offline.",
    "PLDT down, DITO is up. Speed is limited.",
    "PLDT down, Converge is up. Speed is limited.",
    "PLDT restored. Full speed restored.",
    "Connection speed is limited. PLDT is down, running DITO.",
    "Solar Battery fully charged.",
    "Solar production has ended for the day.",
    "Warning. Solar insufficient.",
    "Solar production is high.",
    "Warning.",
    "Warning!",
    "Alert.",
    "Notice.",
    "This is a test of the solar alerts.",
    "Earthquake detected. Take cover immediately.",
]

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
_prewarm_lock = threading.Lock()


def resolve_voice(voice=None):
    """Return a validated voice ID from the allowlist, falling back to DEFAULT_VOICE."""
    if isinstance(voice, str) and voice.strip() in ALLOWED_VOICES:
        return voice.strip()
    return DEFAULT_VOICE


def resolve_rate(rate=None):
    """Normalize a speech rate (int or '+/-N%') clamped to [-30, +30] for edge-tts."""
    if rate is None:
        return DEFAULT_RATE
    try:
        if isinstance(rate, str):
            cleaned = rate.strip().rstrip("%")
            val = int(float(cleaned))
        else:
            val = int(rate)
    except (TypeError, ValueError):
        return DEFAULT_RATE
    val = max(-30, min(30, val))
    return f"{val:+d}%"


def split_segments(text):
    """Split text on sentence boundaries, grouping consecutive digit-free sentences together.

    Purely static alerts stay a single natural MP3; mixed static + numeric alerts split right
    before the numeric sentence so the cached prefix plays immediately while the dynamic tail
    synthesizes in parallel.
    """
    clean = (text or "").strip()
    if not clean:
        return []

    sentences = [s.strip() for s in _SENTENCE_SPLIT_RE.split(clean) if s.strip()]
    if len(sentences) <= 1:
        return sentences

    groups = []
    static_buf = []
    for sentence in sentences:
        if any(ch.isdigit() for ch in sentence):
            if static_buf:
                groups.append(" ".join(static_buf))
                static_buf = []
            groups.append(sentence)
        else:
            static_buf.append(sentence)
    if static_buf:
        groups.append(" ".join(static_buf))
    return groups


def _cache_path(cache_dir, voice, rate, text):
    key = hashlib.sha256(f"{voice}|{rate}|{text}".encode("utf-8")).hexdigest()[:24]
    return os.path.join(cache_dir, f"{key}.mp3")


_pinned = set()     # alert phrases that must survive pruning, so they still play without internet


def _prune_cache(cache_dir, max_files=MAX_CACHE_FILES):
    try:
        entries = []
        with os.scandir(cache_dir) as it:
            for entry in it:
                if entry.is_file() and entry.name.endswith(".mp3") and entry.path not in _pinned:
                    entries.append((entry.stat().st_mtime, entry.path))
        if len(entries) <= max_files:
            return
        entries.sort(key=lambda x: x[0])
        for _, old_path in entries[: len(entries) - max_files]:
            try:
                os.unlink(old_path)
            except OSError:
                pass
    except OSError:
        pass


def _write_atomic(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp_path = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
    with open(tmp_path, "wb") as f:
        f.write(data)
    os.replace(tmp_path, path)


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
    gTTS(text=text, lang=lang, tld="com", timeout=GTTS_TIMEOUT).write_to_fp(buf)
    return buf.getvalue()


def synthesize_mp3_bytes(text, voice=None, rate="+0%", timeout=12, cache_dir=None):
    """Synthesize text to MP3 bytes using cache -> edge-tts -> gTTS fallback."""
    clean_text = (text or "").strip()
    if not clean_text:
        raise ValueError("No text provided for TTS")

    selected_voice = resolve_voice(voice)
    selected_rate = resolve_rate(rate)
    cached = _cache_path(cache_dir, selected_voice, selected_rate, clean_text) if cache_dir else None

    if cached and os.path.exists(cached) and os.path.getsize(cached) > 0:
        try:
            os.utime(cached, None)
            with open(cached, "rb") as f:
                return f.read()
        except OSError:
            pass

    try:
        audio = _run_edge_tts(clean_text, selected_voice, rate=selected_rate, timeout=timeout)
        if audio:
            if cached:
                try:
                    _write_atomic(cached, audio)
                    _prune_cache(cache_dir)
                except OSError as exc:
                    logger.warning("[TTS] Cache write failed: %s", exc)
            return audio
    except Exception as exc:
        logger.warning("[TTS] edge-tts failed (%s), falling back to gTTS: %s", selected_voice, exc)

    # Never cache gTTS fallback so offline blips don't replace neural voices permanently.
    audio = _run_gtts(clean_text, selected_voice)
    if not audio:
        raise RuntimeError("TTS synthesis returned empty audio")
    return audio


def get_or_synthesize_file(text, voice=None, cache_dir=None, fallback_dir="/tmp", rate="+0%", timeout=12):
    """Return (mp3_path, is_temp) using disk cache for edge-tts and temp file for gTTS fallback."""
    clean_text = (text or "").strip()
    if not clean_text:
        raise ValueError("No text provided for TTS")

    selected_voice = resolve_voice(voice)
    selected_rate = resolve_rate(rate)
    cached = _cache_path(cache_dir, selected_voice, selected_rate, clean_text) if cache_dir else None

    if cached and os.path.exists(cached) and os.path.getsize(cached) > 0:
        try:
            os.utime(cached, None)
        except OSError:
            pass
        return cached, False

    try:
        audio = _run_edge_tts(clean_text, selected_voice, rate=selected_rate, timeout=timeout)
        if audio:
            if cached:
                _write_atomic(cached, audio)
                _prune_cache(cache_dir)
                return cached, False
            fd, tmp_path = tempfile.mkstemp(prefix="tts_", suffix=".mp3", dir=fallback_dir)
            with os.fdopen(fd, "wb") as f:
                f.write(audio)
            return tmp_path, True
    except Exception as exc:
        logger.warning("[TTS] edge-tts failed (%s), falling back to gTTS: %s", selected_voice, exc)

    audio = _run_gtts(clean_text, selected_voice)
    if not audio:
        raise RuntimeError("TTS synthesis returned empty audio")
    fd, tmp_path = tempfile.mkstemp(prefix="tts_fallback_", suffix=".mp3", dir=fallback_dir)
    with os.fdopen(fd, "wb") as f:
        f.write(audio)
    return tmp_path, True


def start_file(text, **kwargs):
    """Start get_or_synthesize_file in the background. Returns wait(seconds) -> (path, is_temp),
    or None if it failed or is not ready in time. For alarms that must never wait for the internet."""
    result = []

    def _worker():
        try:
            result.append(get_or_synthesize_file(text, **kwargs))
        except Exception as exc:
            logger.warning("[TTS] Voice not ready: %s", exc or type(exc).__name__)

    worker = threading.Thread(target=_worker, name="TtsStartFile", daemon=True)
    worker.start()

    def wait(seconds):
        worker.join(seconds)
        return result[0] if result else None

    return wait


def synthesize_to_file(text, out_path, voice=None, rate="+0%", timeout=12, cache_dir=None):
    """Synthesize text to a specific MP3 path on disk. Returns True on success."""
    audio = synthesize_mp3_bytes(text, voice=voice, rate=rate, timeout=timeout, cache_dir=cache_dir)
    _write_atomic(out_path, audio)
    return True


def cache_status(voice, cache_dir, rate="+0%"):
    """Return how many PREWARM_PHRASES are cached for the given voice and rate."""
    selected_voice = resolve_voice(voice)
    selected_rate = resolve_rate(rate)
    cached = 0
    if cache_dir:
        for phrase in PREWARM_PHRASES:
            target = _cache_path(cache_dir, selected_voice, selected_rate, phrase)
            if os.path.exists(target) and os.path.getsize(target) > 0:
                cached += 1
    return {"voice": selected_voice, "rate": selected_rate, "cached": cached, "total": len(PREWARM_PHRASES)}


def prewarm_sync(voice, cache_dir, rate="+0%"):
    """Synchronously pre-warm PREWARM_PHRASES for voice/rate and return status dict."""
    selected_voice = resolve_voice(voice)
    selected_rate = resolve_rate(rate)
    if not cache_dir:
        return {"voice": selected_voice, "rate": selected_rate, "cached": 0, "total": len(PREWARM_PHRASES)}
    os.makedirs(cache_dir, exist_ok=True)
    for phrase in PREWARM_PHRASES:
        target = _cache_path(cache_dir, selected_voice, selected_rate, phrase)
        if os.path.exists(target) and os.path.getsize(target) > 0:
            continue
        try:
            audio = _run_edge_tts(phrase, selected_voice, rate=selected_rate, timeout=12)
            if audio:
                _write_atomic(target, audio)
        except Exception as exc:
            logger.warning("[TTS] Prewarm failed for %r: %s", phrase, exc)
            break
    _prune_cache(cache_dir)
    return cache_status(selected_voice, cache_dir, rate=selected_rate)


def prewarm_common_alerts(voice, cache_dir, rate="+0%"):
    """Pre-warm static alert phrases into disk cache in the background (skips cached entries)."""
    if not cache_dir:
        return
    selected_voice = resolve_voice(voice)
    selected_rate = resolve_rate(rate)

    def _worker():
        if not _prewarm_lock.acquire(blocking=False):
            return
        try:
            os.makedirs(cache_dir, exist_ok=True)
            for phrase in PREWARM_PHRASES:
                target = _cache_path(cache_dir, selected_voice, selected_rate, phrase)
                if os.path.exists(target) and os.path.getsize(target) > 0:
                    continue
                try:
                    audio = _run_edge_tts(phrase, selected_voice, rate=selected_rate, timeout=12)
                    if audio:
                        _write_atomic(target, audio)
                except Exception as exc:
                    logger.warning("[TTS] Prewarm failed for %r: %s", phrase, exc)
                    break
            _prune_cache(cache_dir)
        finally:
            _prewarm_lock.release()

    threading.Thread(target=_worker, daemon=True).start()


_custom_prewarm_lock = threading.Lock()


def prewarm_phrases_async(phrases, voice, cache_dir, rate="+0%"):
    """Pre-warm a custom list of phrases (using split_segments) into disk cache in the background."""
    if not cache_dir or not phrases:
        return
    selected_voice = resolve_voice(voice)
    selected_rate = resolve_rate(rate)
    segments = []
    seen = set()
    for phrase in phrases:
        for seg in split_segments(phrase):
            if seg and seg not in seen:
                seen.add(seg)
                segments.append(seg)
    if not segments:
        return
    _pinned.update(_cache_path(cache_dir, selected_voice, selected_rate, seg) for seg in segments)

    def _worker():
        pending = [(seg, _cache_path(cache_dir, selected_voice, selected_rate, seg)) for seg in segments]
        for attempt in range(PREWARM_ROUNDS):
            if attempt:
                time.sleep(PREWARM_RETRY_SECS)
            with _custom_prewarm_lock:
                os.makedirs(cache_dir, exist_ok=True)
                synthesized, failed = 0, []
                for seg, target in pending:
                    if os.path.exists(target) and os.path.getsize(target) > 0:
                        continue
                    try:
                        audio = _run_edge_tts(seg, selected_voice, rate=selected_rate, timeout=30)
                        if not audio:
                            raise RuntimeError("empty audio")
                        _write_atomic(target, audio)
                        synthesized += 1
                    except Exception as exc:
                        logger.warning("[TTS] Custom prewarm failed for %r: %s", seg, exc or type(exc).__name__)
                        failed.append((seg, target))
                if synthesized:
                    _prune_cache(cache_dir)
                    logger.info("[TTS] Pre-cached %d alert phrase segment(s) (%s, %s)", synthesized, selected_voice, selected_rate)
            pending = failed
            if not pending:
                return

    threading.Thread(target=_worker, name="TtsPrewarmCustom", daemon=True).start()
