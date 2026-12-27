"""Turns normal TTS audio into a deep, growling monster voice (Speak tab only, never alerts).

Two lowered copies of the voice are mixed: one keeps the words clear, a deeper one that
flutters adds the growl. Then bass, echo and a limiter, so it is never a sudden blast.
Uses the ffmpeg that is already in the container (pip package imageio-ffmpeg).
"""
import os
import subprocess
import tempfile

EFFECT = "monster"
RATE = 24000           # what edge-tts and gTTS produce
SPEED = 0.85           # overall talking speed; both layers must match or they drift apart
CLEAR_PITCH, GROWL_PITCH = 0.74, 0.54
CONVERT_SECS = 30


def _layer(pitch):
    return f"asetrate={int(RATE * pitch)},aresample={RATE},atempo={SPEED / pitch:.4f}"


FILTER = (
    f"[0:a]aresample={RATE},aformat=channel_layouts=mono,asplit[a][b];"
    f"[a]{_layer(CLEAR_PITCH)}[clear];"
    f"[b]{_layer(GROWL_PITCH)},tremolo=f=27:d=0.7,volume=1.1[growl];"
    "[clear][growl]amix=inputs=2:duration=longest:normalize=0,"
    "bass=g=5:f=110,apad=pad_dur=0.6,aecho=0.8:0.75:95|230:0.35|0.22,"
    "alimiter=limit=0.89:level=disabled[out]"
)


def wanted(payload):
    return payload.get("effect") == EFFECT


def _ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def available():
    try:
        return bool(_ffmpeg())
    except Exception:
        return False


def convert(audio):
    """MP3 bytes in, monster MP3 bytes out. Raises if it fails: a plain voice would spoil it."""
    done = subprocess.run(
        [_ffmpeg(), "-hide_banner", "-loglevel", "error", "-i", "pipe:0",
         "-filter_complex", FILTER, "-map", "[out]", "-c:a", "libmp3lame", "-b:a", "96k",
         "-f", "mp3", "pipe:1"],
        input=audio, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=CONVERT_SECS)
    if done.returncode != 0 or not done.stdout:
        raise RuntimeError("Monster voice failed: " + done.stderr.decode(errors="replace")[-200:].strip())
    return done.stdout


def convert_file(path):
    """Monster copy of an MP3 file, in a new temp file that the caller deletes."""
    with open(path, "rb") as fh:
        audio = convert(fh.read())
    fd, out = tempfile.mkstemp(prefix="monster_", suffix=".mp3")
    with os.fdopen(fd, "wb") as fh:
        fh.write(audio)
    return out
