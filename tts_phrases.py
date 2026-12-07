"""Persistent saved TTS phrases with dedicated MP3 files kept until deleted."""

import json
import os
import secrets
import threading

import tts_engine

_phrases_lock = threading.Lock()


def _load_list(store_file):
    if not os.path.exists(store_file):
        return []
    try:
        with open(store_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_list(store_file, items):
    os.makedirs(os.path.dirname(store_file), exist_ok=True)
    tmp_path = f"{store_file}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)
    os.replace(tmp_path, store_file)


def phrase_audio_path(audio_dir, phrase_id):
    safe_id = "".join(c for c in str(phrase_id) if c.isalnum() or c in ("-", "_"))
    return os.path.join(audio_dir, f"{safe_id}.mp3")


def list_phrases(store_file, audio_dir):
    with _phrases_lock:
        items = _load_list(store_file)
    result = []
    for item in items:
        pid = item.get("id", "")
        path = phrase_audio_path(audio_dir, pid)
        result.append({
            **item,
            "cached": os.path.exists(path) and os.path.getsize(path) > 0,
        })
    return result


def add_phrase(store_file, audio_dir, text, label="", voice=None, rate=None):
    clean_text = (text or "").strip()
    if not clean_text:
        raise ValueError("Phrase text is required")

    selected_voice = tts_engine.resolve_voice(voice)
    selected_rate = tts_engine.resolve_rate(rate)
    clean_label = (label or "").strip() or (clean_text[:36] + ("..." if len(clean_text) > 36 else ""))
    phrase_id = secrets.token_hex(6)
    mp3_path = phrase_audio_path(audio_dir, phrase_id)

    os.makedirs(audio_dir, exist_ok=True)
    tts_engine.synthesize_to_file(clean_text, mp3_path, voice=selected_voice, rate=selected_rate)

    entry = {
        "id": phrase_id,
        "label": clean_label,
        "text": clean_text,
        "voice": selected_voice,
        "rate": selected_rate,
    }
    with _phrases_lock:
        items = _load_list(store_file)
        items.append(entry)
        _save_list(store_file, items)

    return {**entry, "cached": True}


def get_phrase(store_file, phrase_id):
    with _phrases_lock:
        items = _load_list(store_file)
    for item in items:
        if item.get("id") == phrase_id:
            return item
    return None


def ensure_phrase_audio(store_file, audio_dir, phrase_id):
    item = get_phrase(store_file, phrase_id)
    if not item:
        return None, None
    mp3_path = phrase_audio_path(audio_dir, phrase_id)
    if not (os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 0):
        os.makedirs(audio_dir, exist_ok=True)
        tts_engine.synthesize_to_file(item["text"], mp3_path, voice=item.get("voice"), rate=item.get("rate"))
    return item, mp3_path


def delete_phrase(store_file, audio_dir, phrase_id):
    with _phrases_lock:
        items = _load_list(store_file)
        new_items = [i for i in items if i.get("id") != phrase_id]
        if len(new_items) == len(items):
            return False
        _save_list(store_file, new_items)

    mp3_path = phrase_audio_path(audio_dir, phrase_id)
    try:
        if os.path.exists(mp3_path):
            os.unlink(mp3_path)
    except OSError:
        pass
    return True
