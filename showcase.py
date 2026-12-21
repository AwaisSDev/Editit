"""Scrolling music strip. Each column represents the same time in the supplied track."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

from graphics import text
from timeline import RATE


def prepare(spec, decode):
    pieces, tiles = [], []
    for item in spec:
        path = Path(item["file"])
        seconds = float(item.get("seconds", 2.4))
        offset = float(item.get("offset", 0))
        if not 0.25 <= seconds <= 60 or offset < 0:
            raise ValueError("Use 0.25–60 seconds per sample and a nonnegative offset")
        samples = decode(path, offset, seconds, channels=2).reshape(-1, 2)
        if len(samples) < RATE / 4:
            raise ValueError(f"Too little audio at {offset}s in {path}")
        samples *= min(10, 0.15 / max(0.001, np.sqrt(np.mean(samples**2))))
        fade = np.linspace(0, 1, 480)[:, None]
        samples[:480] *= fade
        samples[-480:] *= fade[::-1]
        width = round(84 * len(samples) / RATE)
        tile = Image.new("RGBA", (width, 174))
        d = ImageDraw.Draw(tile)
        text(d, (width // 2, 18), item.get("title", path.stem), 23, width - 12, shadow=True)
        text(d, (width // 2, 46), item.get("mood", ""), 22, width - 12, italic=True, shadow=True)
        d.rounded_rectangle((5, 71, width - 5, 171), 5, "#16458c", outline="#5b8ee1")
        peaks = np.abs(samples)
        scale = 21 / max(np.percentile(peaks, 99.9), 0.001)
        for x, chunk in enumerate(np.array_split(peaks, width - 14), 7):
            for channel, center in enumerate([97, 146]):
                size = min(21, round(chunk[:, channel].max() * scale))
                d.line((x, center - size, x, center + size), "#88b4ff")
        tiles.append((len(samples) / RATE, tile))
        pieces.append(samples)
    if not pieces:
        raise ValueError("The track list is empty")
    return np.concatenate(pieces), tiles


def compose(frame, tiles, t, framing, width=720):
    scale = width / 720
    im = ImageEnhance.Brightness(
        ImageOps.fit(frame, (width, width * 16 // 9), centering=framing)
    ).enhance(0.81)
    playhead, start = width // 2, 0
    for seconds, tile in tiles:
        x = playhead + round((start - t) * 84 * scale)
        if -tile.width * scale < x < width:
            if width != 720:
                tile = tile.resize((round(tile.width * scale), round(tile.height * scale)))
            im.paste(tile, (x, int(658 * scale)), tile)
        start += seconds
    d = ImageDraw.Draw(im)
    d.line((playhead, 720 * scale, playhead, 844 * scale), "white", width=round(3 * scale))
    d.polygon([(x * scale, y * scale) for x, y in [(351, 716), (369, 716), (360, 728)]], "white")
    return im
