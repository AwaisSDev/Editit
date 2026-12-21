"""All layout coordinates use a 720 x 1280 design grid."""

import os
import subprocess
from bisect import bisect_right
from functools import lru_cache
from math import pi, sin
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

RED = "#dc1436"
WHITE = "#faf9f9"
MUTED = "#c2c1c8"


@lru_cache(None)
def face(italic):
    key = "EDITIT_SERIF" if italic else "EDITIT_BOLD"
    if key in os.environ:
        return os.environ[key]
    family = "Liberation Serif:style=Italic" if italic else "DejaVu Sans:style=Bold"
    try:
        return subprocess.check_output(["fc-match", "-f", "%{file}", family], text=True)
    except FileNotFoundError:
        return "Times New Roman Italic.ttf" if italic else "Arial Bold.ttf"


@lru_cache(200)
def font(size, italic=False):
    return ImageFont.truetype(face(italic), size)


def text(draw, xy, value, size, width=630, color=WHITE, italic=False, shadow=False):
    size = int(size)
    while size > 10 and font(size, italic).getlength(value) > width:
        size -= 1
    f = font(size, italic)
    if shadow:
        draw.text((xy[0] + 1, xy[1] + 4), value, "#09090c", font=f, anchor="mm", stroke_width=2)
    draw.text(xy, value, color, font=f, anchor="mm")


def ease(x):
    return 1 - (1 - min(1, max(x, 0))) ** 3


@lru_cache(2)
def board(style="graph"):
    """Stationary square grid with a soft falloff behind the presenter."""
    im = Image.new("RGB", (720, 1280), "#08080a")
    if style == "dots":
        d = ImageDraw.Draw(im)
        for x in range(0, 720, 15):
            for y in range(0, 910, 15):
                d.point((x, y), "#29282d")
        return im
    if style != "graph":
        raise ValueError("Use graph or dots for the scene background")
    grid = Image.new("RGB", im.size, "#101115")
    draw = ImageDraw.Draw(grid)
    for axis, limit in enumerate(grid.size):
        for i in range(-12, 22):
            pos = (360, 480)[axis] + i * 36
            if 0 <= pos < limit:
                color = "#373941" if i % 5 == 0 else "#272930"
                draw.line((pos, 0, pos, 1280) if axis == 0 else (0, pos, 720, pos), color, width=1)
    mask = Image.radial_gradient("L").resize((1152, 1680)).crop((216, 310, 936, 1590))
    mask = mask.point(lambda v: max(0, 255 - (v / 210) ** 2 * 225))

    return Image.composite(grid, im, mask)


def header(d, title, age, cta):
    parts = title.split("|", 1)
    if len(parts) == 1 and len(title) > 19 and " " in title:
        i = min((i for i, c in enumerate(title) if c == " "), key=lambda i: abs(len(title) / 2 - i))
        parts = [title[:i], title[i + 1 :]]
    for i, part in enumerate(parts):
        y = 117 + i * 53 + round(16 * (1 - ease((age - i * 0.06) * 4)))
        if cta and i == len(parts) - 1:
            w = min(326, int(font(49).getlength(part) / 2) + 19)
            d.rectangle((360 - w, y - 30, 360 + w, y + 29), RED)
        text(d, (360, y), part.strip(), 50 if cta or i else 46, italic=i == 1 and not cta)


@lru_cache(32)
def gem(active):
    im = Image.new("RGB", (540, 550), "#08080a")
    halo = Image.new("RGB", im.size, "#08080a")
    p = [(270, 58), (428, 275), (270, 492), (112, 275)]
    for i in range(4):
        poly = [p[i - 1], p[i], (270, 275)]
        ImageDraw.Draw(halo).polygon(poly, "#860522" if active > i else "#302e36")
    im = halo.filter(ImageFilter.GaussianBlur(42))
    d = ImageDraw.Draw(im)
    for i in range(4):
        a, b = p[i - 1], p[i]
        base = (128, 3, 26) if active > i else (32, 31, 37)
        for j in range(101):
            u = j / 100

            def inner(point, u=u):
                return (270 + (point[0] - 270) * u, 275 + (point[1] - 275) * u)

            light = int(72 * (1 - u) ** 4 + 38 * u**5 + 22 * sin(u * pi))
            d.line([inner(a), inner(b)], tuple(c + light for c in base), width=4)
        d.line([a, b, (270, 275)], "#ffbac6" if active > i else "#b4b2b7", width=2)
    return im


def diamond(im, d, scene, age, duration):
    active = scene.get("active", 4)
    lit = min(active, int(age / max(0.28, duration * 0.18)) + 1) if active == 4 else active
    side = round(450 + 90 * ease(age * 2.8))
    # Screen the halo into the grid so there is no opaque square around the diamond.
    x, y = 360 - side // 2, 486 - side // 2
    layer = gem(lit).resize((side, side))
    glow = ImageChops.subtract(layer, Image.new("RGB", layer.size, "#08080a"))
    merged = ImageChops.screen(im.crop((x, y, x + side, y + side)), glow)
    mask = Image.new("L", layer.size)
    ImageDraw.Draw(mask).polygon(
        [
            (side // 2, round(0.105 * side)),
            (round(0.793 * side), side // 2),
            (side // 2, round(0.895 * side)),
            (round(0.207 * side), side // 2),
        ],
        255,
    )
    merged.paste(layer, (0, 0), mask)
    im.paste(merged, (x, y))
    for i, label in enumerate(scene["labels"][:4]):
        x, y = [(133, 354), (587, 354), (587, 618), (133, 618)][i]
        text(d, (x, y), label, 27, 204, WHITE if i < lit else "#75747e")
        x2 = 275 if x < 360 else 445
        d.line(
            [(x, 385 if y < 480 else 587), (x2, 385 if y < 480 else 587)],
            RED if i < lit else "#494852",
            width=2,
        )


@lru_cache(10)
def photo(path):
    with Image.open(Path(path)) as image:
        return ImageOps.exif_transpose(image).convert("RGB")


def cards(im, d, scene, age, duration):
    labels = scene["labels"][:4] or [scene["title"]]
    n = len(labels)
    assets = scene.get("assets", [])
    wide = scene["mode"] == "timeline"
    pitch = 660 / n
    w = int(min(365, pitch - 16))
    h = min(451, int(w * 1.58))
    centers = [round(360 + (i - (n - 1) / 2) * pitch) for i in range(n)]
    focus = (
        bisect_right(scene["cues"], age) - 1
        if "cues" in scene
        else min(n - 1, int(age / duration * n))
    )
    y = 644 if wide else 470 + h // 2
    if wide:
        d.line((0, y, 720, y), "#88888f", width=2)
        d.line((0, y, centers[focus], y), RED, width=3)
    for i, (x, label) in enumerate(zip(centers, labels, strict=True)):
        arrival = ease((age - min(0.17, duration / (2 * n)) * i) * 3.5)
        if not arrival:
            continue
        bot = y - (68 if wide else 0) + int(54 * (1 - arrival))
        top = bot - (min(340, h) if wide else h)
        left = x - w // 2
        col = RED if focus == i else "#696971"
        rect = (left, top, left + w, bot)
        if i < len(assets):
            shape = (w, bot - top)
            mask = Image.new("L", shape)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, shape[1] - 1), 15, 255)
            im.paste(ImageOps.fit(photo(assets[i]), shape), (left, top), mask)
        else:
            d.rounded_rectangle(rect, 15, "#17171c")
            mid = (top + bot) // 2
            r = int(min(w * 0.32, (bot - top) * 0.26))
            d.ellipse((x - r, mid - r, x + r, mid + r), outline="#33333a", width=4)
            d.arc(
                (x - r, mid - r, x + r, mid + r),
                -90,
                -90 + 360 * ease((age - i * 0.16) * 1.6),
                col,
                width=5,
            )
            text(d, (x, mid), f"{i + 1:02d}", r, w - 22, italic=True)
        d.rounded_rectangle(rect, 15, outline=col, width=3 if focus == i else 1)
        if wide:
            d.line((x, bot, x, y), MUTED, width=2)
            d.ellipse((x - 12, y - 12, x + 12, y + 12), col, WHITE, width=2)
        text(d, (x, y + 56), label, 31, w, WHITE if focus == i else MUTED)


def compose(frame, scene, age, duration, caption, since, framing, width=720):
    mode = scene["mode"]
    scale = width / 720
    height = width * 16 // 9
    if mode == "face":
        w = int(width * (1 + 0.045 * age / duration))
        im = ImageOps.fit(frame, (w, round(w * 16 / 9)), centering=framing)
        x, y = (w - width) // 2, (im.height - height) // 2
        im = im.crop((x, y, x + width, y + height))
    else:
        im = board(scene.get("background", "graph")).copy()
        d = ImageDraw.Draw(im)
        header(d, scene["title"], age, mode == "cta")
        if mode == "diamond":
            diamond(im, d, scene, age, duration)
        else:
            cards(im, d, scene, age, duration)
        if width != 720:
            im = im.resize((width, height), Image.Resampling.LANCZOS)
        pane = ImageOps.fit(frame, (int(628 * scale), int(364 * scale)), centering=framing)
        mask = Image.new("L", pane.size)
        ImageDraw.Draw(mask).rounded_rectangle(
            (0, 0, pane.width - 1, pane.height + 60), radius=int(35 * scale), fill=255
        )
        im.paste(pane, (int(46 * scale), int(916 * scale)), mask)
    if caption:
        text(
            ImageDraw.Draw(im),
            (width // 2, round(824 * scale)),
            caption,
            scale * (46 + 4 * max(0, 1 - since * 12)),
            round(630 * scale),
            shadow=True,
        )
    return im
