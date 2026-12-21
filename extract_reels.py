"""Cut the two reference edits from local copies. Times apply only to the reviewed versions."""

import argparse
import csv
import subprocess
import wave
from pathlib import Path

import numpy as np

from timeline import RATE

# Each tuple gives the clip name, source in/out, and recommended sync point in source seconds.
ISOLATED = [
    ("8 Bit Talking", 0.095, 2.535, 0.117),
    ("Old Flash", 2.66, 3.66, 2.883),
    ("Cinematic Whoosh", 4.095, 6.56, 4.67),
    ("Night Vision", 6.682, 8.32, 6.74),
    ("Nextel", 8.552, 8.993, 8.644),
    ("Digital Text", 9.07, 9.615, 9.095),
    ("Riser", 9.615, 13.795, 11.6),
    ("Counter", 14.032, 14.977, 14.056),
    ("Bicycle Chain", 15.047, 15.779, 15.075),
    ("Camera Click", 16.27, 17.018, 16.788),
    ("Shine", 17.155, 18.34, 17.63),
    ("Whoosh", 18.493, 19.59, 18.77),
]
FILTERED = [
    ("Data U", 2.418, 3.283, 2.485),
    ("Mechanical Clicks", 3.523, 4.915, 3.546),
    ("Single Click", 4.145, 4.243, 4.162),
    ("Data Process", 6.565, 7.381, 6.626),
]
HITS = (3.546, 3.754, 3.964, 4.162, 4.365, 4.588, 4.830)


def decode(path, duration):
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(path.resolve()),
        "-map",
        "0:a:0",
        "-ar",
        str(RATE),
        "-ac",
        "2",
        "-f",
        "f32le",
        "-",
    ]
    samples = np.frombuffer(subprocess.check_output(command), "<f4").reshape(-1, 2)
    if abs(len(samples) / RATE - duration) > 0.08:
        raise ValueError(f"Expected the {duration}s version of {path.name}. Check source timing.")
    return samples


def clean(samples, name, start):
    # Piano is wide and predominantly low. Preserve the centered transients.
    mid = samples.mean(axis=1)
    freq = np.fft.rfftfreq(len(mid), 1 / RATE)
    cutoff = {"Data U": 3200, "Data Process": 3900}.get(name, 950)
    gain = np.clip((freq - cutoff * 0.75) / (0.5 * cutoff), 0, 1)
    result = np.fft.irfft(np.fft.rfft(mid) * (0.5 - 0.5 * np.cos(np.pi * gain)), n=len(mid))
    if "Click" in name:
        t = np.arange(len(mid)) / RATE + start
        mask = np.zeros_like(t)
        for hit in HITS:
            mask = np.maximum(
                mask,
                np.clip((t - hit + 0.013) / 0.007, 0, 1) * np.clip((hit + 0.051 - t) / 0.028, 0, 1),
            )
        result *= mask
    return np.repeat(result[:, None], 2, axis=1)


def cut(source, entry, filtered):
    name, start, end, _ = entry
    x = source[round(start * RATE) : round(end * RATE)].copy()
    if filtered:
        x = clean(x, name, start)
    fade = min(len(x) // 4, round(0.005 * RATE))
    ramp = np.sin(np.linspace(0, np.pi / 2, fade)) ** 2
    x[:fade] *= ramp[:, None]
    x[-fade:] *= ramp[::-1, None]
    peak = np.max(np.abs(x))
    if peak < 1e-5:
        raise ValueError(f"Empty clip for {name}")
    return np.round(x * (29000 / peak)).astype("<i2")


def extract(first, second, folder):
    sources = [decode(first, 19.607), decode(second, 8.523)]
    folder.mkdir(parents=True, exist_ok=False)
    with (folder / "cues.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["File", "Reel", "Start (s)", "End (s)", "Sync offset (ms)", "Processing"])
        for i, entry in enumerate(ISOLATED + FILTERED):
            filtered = i >= len(ISOLATED)
            name, start, end, sync = entry
            samples = cut(sources[int(filtered)], entry, filtered)
            with wave.open(str(folder / (name + ".wav")), "wb") as out:
                out.setparams((2, 2, RATE, 0, "NONE", ""))
                out.writeframes(samples.tobytes())
            writer.writerow(
                [
                    name + ".wav",
                    "DgQRhV_yuKl" if filtered else "Dd3r5DyxYxX",
                    start,
                    end,
                    round((sync - start) * 1000),
                    "Filtered mix" if filtered else "Direct cut",
                ]
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("isolated", type=Path, help="Dd3r5DyxYxX media")
    p.add_argument("mixed", type=Path, help="DgQRhV_yuKl media")
    p.add_argument("--out", type=Path, default=Path("input/reel-sfx"))
    args = p.parse_args()
    extract(args.isolated, args.mixed, args.out)
