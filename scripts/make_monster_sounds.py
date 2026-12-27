"""One-time generator for audio/sounds/monster_*.mp3 (all synthetic, so no copyright issue).

Run on the Mac, not the Pi. Needs: pip install numpy imageio-ffmpeg edge-tts
Usage: python scripts/make_monster_sounds.py [output folder]
"""
import os
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import monster_voice  # noqa: E402
import tts_engine  # noqa: E402

SR = 24000
rng = np.random.default_rng(13)


def band(x, low, high):
    """Keep only low..high Hz."""
    spec, freq = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(spec * np.exp(-(low / np.maximum(freq, 1)) ** 4 - (freq / high) ** 4), len(x))


def wander(n, hz):
    """Slow random movement between about -1 and 1."""
    points = rng.uniform(-1, 1, int(n / SR * hz) + 3)
    return np.interp(np.arange(n) * hz / SR, np.arange(len(points)), points)


def shape(n, points):
    """Volume curve from (seconds, level) points."""
    t, level = zip(*points)
    return np.interp(np.arange(n) / SR, t, level)


def throat(secs, pitch, rough, mouths):
    """Rough buzz through mouth resonances: the base of the growl and the roar."""
    n = int(secs * SR)
    f0 = pitch(np.arange(n) / SR) * (1 + 0.06 * wander(n, 9) + 0.05 * wander(n, 40))
    phase = np.cumsum(f0) / SR
    buzz = 2 * (phase % 1) - 1 + 0.8 * (2 * ((phase / 2) % 1) - 1)
    flutter = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(24 + 6 * wander(n, 5)) / SR)
    raw = (buzz + rough * rng.normal(size=n)) * flutter
    return np.tanh(2 * sum(gain * band(raw, mid * .65, mid * 1.45) for mid, gain in mouths))


def growl():
    x = throat(3.6, lambda t: 62 + 14 * np.sin(np.pi * t / 3.6), .5, [(170, 1.2), (420, 1), (950, .5)])
    return x * shape(len(x), [(0, 0), (.5, .6), (1.6, 1), (2.6, .8), (3.6, 0)])


def roar():
    x = throat(3.2, lambda t: np.interp(t, [0, .35, 1.4, 3.2], [85, 150, 125, 55]), .9,
               [(260, 1), (650, 1.3), (1300, .9), (2400, .4)])
    return x * shape(len(x), [(0, 0), (.25, .9), (.9, 1), (1.8, .75), (3.2, 0)])


def door():
    """Stick-slip creak: clicks whose rate rises and falls, ringing in the wood."""
    n = int(4.2 * SR)
    rate = shape(n, [(0, 14), (.9, 45), (1.7, 24), (2.7, 75), (3.6, 38), (4.2, 12)]) * (1 + .22 * wander(n, 7))
    clicks = (np.diff(np.floor(np.cumsum(rate) / SR), prepend=0) > 0) * rng.uniform(.5, 1, n)
    t = np.arange(int(.09 * SR)) / SR
    ring = sum(g * np.sin(2 * np.pi * f * t) * np.exp(-t * d)
               for f, g, d in [(340, .6, 40), (710, 1, 55), (1180, .8, 70), (1930, .5, 95)])
    x = np.convolve(clicks, ring)[:n]
    return x * shape(n, [(0, 0), (.3, .6), (1.7, .7), (2.7, 1), (3.8, .7), (4.2, 0)])


def footsteps():
    """Six heavy steps coming closer."""
    x, step = np.zeros(int(5.8 * SR)), int(.7 * SR)
    t = np.arange(step) / SR
    for i in range(6):
        thud = np.sin(2 * np.pi * (52 * t + 2.2 * (1 - np.exp(-t * 28)))) * np.exp(-t * 9)
        scuff = band(rng.normal(size=step), 120, 900) * np.exp(-t * 26)
        start = int((.1 + i * .88 + rng.uniform(-.03, .03)) * SR)
        x[start:start + step] += (.35 + .13 * i) * (np.tanh(2.2 * thud) + 1.4 * scuff)
    return x


def room(x):
    """Dark hall echo."""
    n = int(1.3 * SR)
    tail = band(rng.normal(size=n), 80, 2200) * np.exp(-np.arange(n) / SR * 4.5)
    size = len(x) + n
    wet = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(tail, size), size)
    return np.pad(x, (0, n)) / np.abs(x).max() + .4 * wet / np.abs(wet).max()


def save(name, x, folder):
    pcm = (x / np.abs(x).max() * .85 * 32767).astype("<i2").tobytes()
    path = os.path.join(folder, f"monster_{name}.mp3")
    subprocess.run([monster_voice._ffmpeg(), "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1",
                    "-i", "pipe:0", "-b:a", "96k", path], input=pcm, check=True)
    print(path)


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "audio", "sounds")
    for name, make in {"growl": growl, "roar": roar, "creaky_door": door, "footsteps": footsteps}.items():
        save(name, room(make()), folder)
    laugh = tts_engine.synthesize_mp3_bytes("Mwah! Ha! Ha! Ha! Ha! Haaa!", voice="en-US-GuyNeural", rate="-10%")
    path = os.path.join(folder, "monster_evil_laugh.mp3")
    with open(path, "wb") as fh:
        fh.write(monster_voice.convert(laugh))
    print(path)


if __name__ == "__main__":
    main()
