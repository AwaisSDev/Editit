"""Standalone sound examples. Waveform and playhead share one clock."""

from bisect import bisect_right

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from extract_reels import HITS, ISOLATED
from graphics import board, photo, text
from sfx import library, pattern, place
from timeline import RATE

GRID = [(1.85, "Data"), (3.45, "Click"), (5.25, "Shine"), (6.3, "Ratchet"), (7.7, "Charge")]
GLOW = [
    (0.15, "Pixel talk"),
    (2.65, "Flash"),
    (4.15, "Impact"),
    (6.6, "Scan"),
    (8.5, "Radio"),
    (9.12, "Data"),
    (10.12, "Riser"),
    (14, "Counter"),
    (15.05, "Ratchet"),
    (16.4, "Shutter"),
    (17.45, "Shine"),
    (18.62, "Whoosh"),
]


# The fifth source has music across its later cuts. Use clean accents from
# the other reel for the two transitions without separable effects.
REEL_GRID = [
    (1.85, "Data U"),
    (3.546, "Mechanical Clicks"),
    (5.3, "Shine"),
    (6.565, "Data Process"),
    (7.77, "Whoosh"),
]


def prepare(style, sounds=None):
    sounds = library() if sounds is None else sounds
    sampled = "Single Click" in sounds
    grid = style == "grid"
    length = 8.55 if grid else 19.6
    rate = 245 if grid else 88
    audio = np.zeros(round(RATE * length), dtype="f")
    events = GRID if grid else GLOW
    if sampled:
        events = REEL_GRID if grid else [(start, name) for name, start, _, _ in ISOLATED]
    for t, name in events:
        effect = sounds[name]
        if name == "Click":
            effect = pattern([effect], 0.2, 7)
        if grid and sampled:
            t = {"Data U": 2.418, "Mechanical Clicks": 3.523, "Shine": 4.825, "Whoosh": 7.68}.get(
                name, t
            )
        place(audio, effect, t, 0.62)
    if grid:
        place(audio, sounds["Whoosh"], 1.573 if sampled else 1.64, 0.38)
        place(audio, sounds["Single Click" if sampled else "Click"], 8.09, 0.7)
    elif not sampled:
        place(audio, sounds["Impact"], 11.5, 0.5)
    strip = Image.new("RGBA", (round(length * rate) + 300, 210))
    d = ImageDraw.Draw(strip)
    color = "#78b2ff" if grid else "#ffeed8"
    d.line((150, 105, strip.width - 150, 105), color, 1)
    for x, chunk in enumerate(np.array_split(audio, strip.width - 300), 150):
        peak = int(np.sqrt(np.max(np.abs(chunk))) * 61)
        d.line((x, 105 - peak, x, 105 + peak), color, width=1)
    if not grid:
        for i, (t, label) in enumerate(events):
            text(d, (150 + round(t * rate) + 22, 32 if i % 2 == 0 else 175), label, 22, 158)
        blur = strip.filter(ImageFilter.GaussianBlur(9))
        strip = Image.alpha_composite(blur, strip)
    return np.repeat(audio[:, None], 2, axis=1), (strip, rate, events)


def grid_frame(frame, args, t, framing, events):
    if t < GRID[0][0]:
        im = ImageOps.fit(frame, (720, 1280), centering=framing)
        text(ImageDraw.Draw(im), (360, 240), args.title or "Listen to the edit", 50, shadow=True)
        return im
    im = board().copy()
    d = ImageDraw.Draw(im)
    x = round(720 * (t % 1))
    d.line((x, 86, x, 1280), "#742031", 2)
    d.polygon([(x - 10, 84), (x + 10, 84), (x, 102)], "#ff4053")
    i = bisect_right([e[0] for e in events], t) - 1
    start, name = events[i]
    text(d, (360, 220), "TOP 5", 84)
    text(d, (360, 303), "SOUND EFFECTS", 42, color="#609eff")
    text(d, (360, 375), name.upper(), 34, color="#ffdd73" if i == 1 else "white")
    d.rounded_rectangle((135, 405, 585, 565), 21, "#0c1d33")
    d.rounded_rectangle((52, 590, 668, 1046), 34, "#0c0c10")
    mask = Image.new("L", (616, 456))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 615, 455), 34, 255)

    def shot(j):
        if args.assets:
            source = photo(args.assets[j % len(args.assets)])
        else:
            source = frame
        return ImageOps.fit(source, mask.size, centering=framing)

    if i == 1:
        pane = Image.new("RGB", mask.size, "#a40926")
        beats = ["Every", "Every cut", "Every cut has", "a", "rhythm", "of its", "own."]
        word = beats[
            bisect_right(HITS, t) - 1 if events is REEL_GRID else min(6, int((t - start) * 5))
        ]
        text(ImageDraw.Draw(pane), (308, 228), word, 50, 555)
    else:
        k = max(0, i - 1)
        pane = shot(k)
        if i >= 3 and t - start < 0.44:
            prior = shot(k - 1)
            for col in range(7):
                for row in range(6):
                    step = (col + row * 3) % 11
                    box = (88 * col, 76 * row, 88 * (col + 1), 76 * (row + 1))
                    if step * 0.037 > t - start:
                        pane.paste(prior.crop(box), box)
                    elif t - start - step * 0.037 < 0.042:
                        pane.paste("#fcf5e6", box)
    im.paste(pane, (52, 590), mask)
    text(d, (360, 1110), args.cta or "Which one would you use?", 37)
    return im


def compose(frame, tiles, t, framing, width, args):
    strip, rate, events = tiles
    if args.sfx_reel == "glow":
        im = Image.new("RGB", (720, 1280), "#0c0b0b")
        im.paste(ImageOps.fit(frame, (720, 710), centering=framing), (0, 570))
        d = ImageDraw.Draw(im)
        text(d, (360, 174), args.title or "SOUND PALETTE", 60)
        text(d, (360, 238), "12 editing effects", 40, italic=True)
        if args.cta:
            text(d, (360, 530), args.cta, 24)
        y, half = 403, 360
    else:
        im = grid_frame(frame, args, t, framing, events)
        y, half = 485, 214
    if args.sfx_reel == "glow" or t >= GRID[0][0]:
        x = round(t * rate) + 150
        view = (
            strip.crop((x - half, 40, x + half, 170))
            if half == 214
            else strip.crop((x - half, 0, x + half, 210))
        )
        im.paste(view, (360 - half, y - view.height // 2), view)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((356, y - 66, 364, y + 66), 4, "#ffd9a0" if half == 360 else "#fffaff")
    return im if width == 720 else im.resize((width, width * 16 // 9))
