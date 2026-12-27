"""Voice effects for the Speak tab (monster, demon, ghost...), never used by alerts.

Each effect reshapes normal TTS audio; LOUD then makes it carry on a small speaker, which
cannot play deep bass: bass it would waste is cut, the 2-3 kHz range that makes words clear
is raised, quiet parts are lifted, and a limiter stops sudden blasts.
Uses the ffmpeg that is already in the container (pip package imageio-ffmpeg).
"""
import os
import subprocess
import tempfile

RATE = 24000           # what edge-tts and gTTS produce
CONVERT_SECS = 30
LOUD = ("highpass=f=170,equalizer=f=700:t=q:w=0.8:g=4,equalizer=f=2600:t=q:w=0.8:g=7,"
        "dynaudnorm=f=120:g=5:p=0.95:m=25,volume=2.6,asoftclip=type=tanh,"
        "alimiter=limit=0.94:level=disabled")


def _layer(pitch, speed):
    """Change pitch and speed separately. Layers mixed together need the same speed."""
    return f"asetrate={int(RATE * pitch)},aresample={RATE},atempo={speed / pitch:.4f}"


def _two(first, second, after):
    return f"asplit[a][b];[a]{first}[x];[b]{second}[y];[x][y]amix=inputs=2:duration=longest:normalize=0,{after}"


def _fft(phase, size):
    return f"afftfilt=real='hypot(re,im)*cos({phase})':imag='hypot(re,im)*sin({phase})':win_size={size}:overlap=0.75"


EFFECTS = {
    "monster": _two(_layer(0.76, 0.85), _layer(0.54, 0.85) + ",tremolo=f=27:d=0.7,volume=0.9",
                    "apad=pad_dur=0.6,aecho=0.8:0.75:95|230:0.3|0.18"),
    "demon": _two(_layer(0.64, 0.8) + ",tremolo=f=38:d=0.5", _layer(0.95, 0.8) + ",volume=0.55",
                  "apad=pad_dur=0.9,aecho=0.8:0.7:60|170|340:0.35|0.25|0.18"),
    "ghost": _layer(1.12, 0.78) + ",vibrato=f=5:d=0.45,apad=pad_dur=1.4,aecho=0.8:0.8:180|360|620:0.45|0.32|0.22",
    "whisper": _layer(0.95, 0.85) + "," + _fft("random(0)*6.283", 256) + ",apad=pad_dur=0.5,aecho=0.8:0.8:130:0.2",
    "robot": _layer(0.95, 0.95) + "," + _fft("0", 512) + ",aecho=0.8:0.8:14:0.4",
    "chipmunk": _layer(1.55, 1.1),
}


def _filter(effect):
    return f"[0:a]aresample={RATE},aformat=channel_layouts=mono,{EFFECTS[effect]},{LOUD}[out]"


def wanted(payload):
    """Name of the effect asked for, or None for the normal voice."""
    name = payload.get("effect")
    return name if isinstance(name, str) and name in EFFECTS else None


def _ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def available():
    try:
        return bool(_ffmpeg())
    except Exception:
        return False


def convert(audio, effect):
    """MP3 bytes in, changed MP3 bytes out. Raises if it fails: a plain voice would spoil it."""
    done = subprocess.run(
        [_ffmpeg(), "-hide_banner", "-loglevel", "error", "-i", "pipe:0",
         "-filter_complex", _filter(effect), "-map", "[out]", "-c:a", "libmp3lame", "-b:a", "96k",
         "-f", "mp3", "pipe:1"],
        input=audio, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=CONVERT_SECS)
    if done.returncode != 0 or not done.stdout:
        raise RuntimeError("Voice effect failed: " + done.stderr.decode(errors="replace")[-200:].strip())
    return done.stdout


def convert_file(path, effect):
    """Changed copy of an MP3 file, in a new temp file that the caller deletes."""
    with open(path, "rb") as fh:
        audio = convert(fh.read(), effect)
    fd, out = tempfile.mkstemp(prefix="voicefx_", suffix=".mp3")
    with os.fdopen(fd, "wb") as fh:
        fh.write(audio)
    return out
