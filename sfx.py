"""Synthesize a fallback bank or load the private WAVs cut by extract_reels."""

import sys
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np

from extract_reels import FILTERED, ISOLATED
from timeline import RATE


def signal(seconds, start, end, noise=0, shape="tail", seed=0):
    t = np.arange(round(seconds * RATE)) / RATE
    u = t / seconds
    rng = np.random.default_rng(seed)
    oscillator = np.sin(2 * np.pi * t * (start + (end - start) * u / 2))
    air = np.convolve(rng.standard_normal(len(t)), np.hanning(13) / 4, mode="same")
    envelope = {"tail": np.exp(-7 * u), "soft": np.sin(np.pi * u) ** 3, "rise": u**2}[shape]
    fade = np.minimum(1, t * 1000) * np.minimum(1, (seconds - t) * 100)
    return ((oscillator * (1 - noise) + air * noise) * envelope * fade).astype("f")


def place(dst, wavelet, time, gain=1):
    a = round(time * RATE)
    b = min(len(dst), a + len(wavelet))
    if 0 <= a < b:
        dst[a:b] += wavelet[: b - a] * gain


def pattern(notes, step, repeats):
    out = np.zeros(round((step * (repeats - 1) + max(map(len, notes)) / RATE) * RATE), dtype="f")
    for i in range(repeats):
        place(out, notes[i % len(notes)], i * step)
    return out


@lru_cache(1)
def library():
    click = signal(0.057, 1680, 315, 0.67)
    knock = signal(0.11, 374, 97, 0.25)
    snap = signal(0.16, 1090, 510, 0.78, seed=24)
    shine = signal(0.68, 1050, 1080) + signal(0.68, 1580, 1630) * 0.45
    sounds = {
        "Pixel talk": pattern(
            [signal(0.058, f, f * 1.27, shape="soft") for f in (310, 417, 380, 269)], 0.083, 20
        ),
        "Flash": pattern([snap, knock, shine * 0.28], 0.062, 3),
        "Impact": signal(0.86, 125, 34, 0.15) + signal(0.86, 360, 45, 0.95, "soft") * 0.28,
        "Scan": signal(0.75, 850, 2250, 0.06, "soft"),
        "Radio": pattern(
            [signal(0.085, 923, 925, shape="soft"), signal(0.085, 1200, 1200, shape="soft")],
            0.09,
            2,
        ),
        "Data": pattern([click, signal(0.048, 1600, 2500, 0.13), snap * 0.45], 0.061, 9),
        "Riser": signal(1.38, 155, 896, 0.75, "rise"),
        "Counter": pattern([click, knock * 0.37], 0.065, 11),
        "Ratchet": pattern([snap * 0.44, click], 0.034, 14),
        "Shutter": pattern([snap, knock, snap * 0.57], 0.05, 3),
        "Shine": shine,
        "Whoosh": signal(0.42, 405, 50, 0.94, "soft"),
        "Click": click,
        "Charge": signal(0.39, 177, 816, 0.18, "rise"),
    }
    return {k: v / max(abs(v).max(), 0.001) for k, v in sounds.items()}


REEL_FOLDER = Path("input/reel-sfx")
OFFSETS = {name: round(sync - start, 3) for name, start, _, sync in ISOLATED + FILTERED}


def bank(choice="auto", folder=REEL_FOLDER):
    if choice == "synth" or (choice == "auto" and not folder.exists()):
        return library()
    result = {}
    for name in OFFSETS:
        path = folder / (name + ".wav")
        with wave.open(str(path), "rb") as f:
            if f.getframerate() != RATE or f.getsampwidth() != 2 or f.getnchannels() != 2:
                raise ValueError(f"Expected a stereo 48 kHz PCM16 cut at {path}")
            samples = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2).mean(axis=1)
        if not samples.size or not np.max(np.abs(samples)):
            raise ValueError(f"Empty clip at {path}")
        result[name] = (samples / np.max(np.abs(samples))).astype("f")
    return result


def events(scenes, reel=False):
    result = []
    for i, scene in enumerate(scenes):
        mode, start = scene["mode"], scene["start"]
        if mode == "face":
            continue
        if i and start >= 0.21:
            result.append({"at": round(start - 0.21, 3), "name": "Whoosh", "db": -12})
        if mode == "cta":
            result.append({"at": start, "name": "Shine", "db": -12})
        elif mode == "diamond":
            result.append({"at": start, "name": "Impact", "db": -10})
        else:
            for cue in scene.get("cues", [0]):
                result.append({"at": round(start + cue, 3), "name": "Click", "db": -6})
    if reel:
        for item in result:
            name = item["name"]
            land = item["at"] + (0.21 if name == "Whoosh" else 0)
            item["name"] = {"Click": "Single Click", "Impact": "Old Flash"}.get(name, name)
            item["at"] = max(0, round(land - OFFSETS[item["name"]], 3))
            item["db"] = {"Click": 4, "Whoosh": -1, "Impact": -4, "Shine": -4}[name]
    return result


def mix(voice, events, sounds=None):
    sounds = library() if sounds is None else sounds
    # Gain in dB relative to the speech RMS, measured at the effect peak.
    level = float(np.std(voice))
    for event in events:
        t, db = event["at"], event.get("db", -10)
        if not 0 <= t < len(voice) / RATE or not -60 <= db <= 6:
            raise ValueError("Set effect times in edited seconds and db between -60 and +6")
        name = event["name"]
        if name not in sounds:
            raise ValueError(
                f"{name} is missing from the selected bank. Check the plan and --sfx-bank."
            )
        place(voice, sounds[name], t, level * 10 ** (db / 20))


def export(folder):
    folder.mkdir(parents=True, exist_ok=False)
    for name, samples in library().items():
        with wave.open(str(folder / (name + ".wav")), "wb") as f:
            f.setparams((1, 2, RATE, 0, "NONE", ""))
            f.writeframes((samples * 29000).astype("<i2").tobytes())


if __name__ == "__main__":
    export(Path(sys.argv[1] if len(sys.argv) > 1 else "output/effects"))
