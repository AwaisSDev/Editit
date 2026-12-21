"""Source timestamps are seconds. Cuts are half-open source frame ranges."""

import math
from itertools import pairwise

import numpy as np

FPS = 24
RATE = 48000
STEP = RATE // FPS
STOP = set(
    """the and that this these those there here when where with what from your have
would could should into just then they really about like want take make very going
some need more you're will it's first second third last here's that's because
which also called right each their them than thing actually been only were""".split()
)


def transcribe(samples, model_name, language):
    from faster_whisper import WhisperModel

    # Low-pass before downsampling the 48k mono mix. Passing PCM also works across PyAV versions.
    speech = samples[: len(samples) // 3 * 3].reshape(-1, 3).mean(axis=1, dtype=np.float32)
    model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=1)
    segments, _ = model.transcribe(
        speech, language=language, beam_size=3, word_timestamps=True, vad_filter=True
    )
    return [
        dict(text=w.word.strip(), start=w.start, end=w.end)
        for s in segments
        for w in s.words
        if w.word.strip()
    ]


def ranges(samples, words, trim):
    count = len(samples) // STEP
    if not trim:
        return [[0, count]]
    # Remove only pauses confirmed by BOTH the waveform and the ASR timestamps.
    quiet = np.mean(samples[: count * STEP].reshape(count, STEP) ** 2, axis=1) < 10 ** (-36 / 10)
    for w in words:
        quiet[max(0, math.floor(w["start"] * FPS)) : math.ceil(w["end"] * FPS)] = False
    edges = np.flatnonzero(np.diff(np.r_[False, quiet, False])).reshape(-1, 2)
    keep, start = [], 0
    for a, b in edges.tolist():
        if b - a < 12:
            continue
        if a:
            keep.append([start, a + 3])
        start = b - 3 if b < count else count
    if start < count:
        keep.append([start, count])
    return keep or [[0, count]]


def retime(words, cuts):
    result, offset = [], 0
    for a, b in cuts:
        for w in words:
            if a <= w["start"] * FPS < b:
                start = w["start"] + offset - a / FPS
                end = min(w["end"], b / FPS) + offset - a / FPS
                result.append(dict(text=w["text"], start=round(start, 3), end=round(end, 3)))
        offset += (b - a) / FPS
    return result


def keywords(words, limit):
    labels = []
    for w in words:
        key = w["text"].strip(' ,.?!:;"“”')
        if (len(key) >= 4 or any(c.isdigit() for c in key)) and key.lower() not in STOP:
            if key.lower() not in [label.lower() for label in labels]:
                labels.append(key[0].upper() + key[1:])
        if len(labels) == limit:
            break
    return labels


def scenes(words, duration, style, title, labels, cta):
    # Snap to speech instead of cutting in the middle of a word.
    cadence = {
        "timeline": [3.1, 1.8, 6.6, 4.3, 7.5, 3.0],
        "diamond": [4.2, 1.9, 5.8, 5.9, 5.1, 3.2],
    }[style]
    modes = {
        "timeline": ["cards", "face", "timeline", "face", "cards", "face"],
        "diamond": ["diamond", "face", "cards", "diamond", "cards", "face"],
    }[style]
    points = labels or keywords(words, 4)
    title = title or " ".join(keywords(words[:16], 3)) or words[0]["text"]
    result, start, index = [], 0.0, 0
    # Prefer the actual spoken action over a fixed-length closing card.
    close = (
        next(
            (
                w["start"]
                for w in words
                if max(1.5, duration - 10) <= w["start"] <= duration - 0.8
                and w["text"].lower().strip(",.!?")
                in {"save", "comment", "follow", "download", "subscribe"}
            ),
            None,
        )
        if cta
        else None
    )
    while start < duration:
        i = index % len(cadence)
        target = start + cadence[i]
        candidates = [
            (abs(w["start"] - target) - 0.5 * prev["text"].endswith((".", "!", "?")), w["start"])
            for prev, w in pairwise(words)
            if abs(w["start"] - target) < 0.85 and w["start"] > start + 1.1
        ]
        end = min(candidates)[1] if candidates else round(target, 3)
        if end > duration - 1.25:
            end = duration
        if close and start < close and end >= close - 1:
            end = close
        elif close and start == close:
            end = duration
        local = [w for w in words if start <= w["start"] < end]
        mode = modes[i]
        if end == duration and cta:
            mode = "cta"
        current = labels or keywords(local, 3) or points
        if mode == "diamond":
            current = points
        data = dict(
            start=start, mode=mode, title=cta if mode == "cta" else title, labels=current, assets=[]
        )
        if mode == "diamond":
            data["active"] = 4 if index == 0 or end == duration else 1 + ((index - 3) // 3) % 4
        result.append(data)
        start, index = end, index + 1
    return result


def validate(plan, frames):
    cuts = plan["cuts"]
    last = 0
    for a, b in cuts:
        if not (isinstance(a, int) and isinstance(b, int) and last <= a < b <= frames):
            raise ValueError("Cuts must be ordered source frame pairs within this take")
        last = b
    length = sum(b - a for a, b in cuts) / FPS
    if not cuts or not plan["scenes"] or plan["scenes"][0]["start"] != 0:
        raise ValueError("Need cuts and a scene starting at zero")
    for seq in (plan["scenes"], plan["words"]):
        if any(not 0 <= x["start"] < length for x in seq) or any(
            a["start"] > b["start"] for a, b in pairwise(seq)
        ):
            raise ValueError("Events must be ordered within the edited duration")
    for word in plan["words"]:
        if not word["text"].strip() or not word["start"] <= word["end"] <= length + 0.001:
            raise ValueError("Check caption text and end times")
    for scene in plan["scenes"]:
        if len(scene.get("labels", [])) > 4 or len(scene.get("assets", [])) > 4:
            raise ValueError("Limit each scene to four cards")
        if scene["mode"] != "face" and not scene.get("title"):
            raise ValueError("Graphic scenes need a title")
        scene.setdefault("labels", [])
        if scene["mode"] not in ("face", "diamond", "timeline", "cards", "cta"):
            raise ValueError(f"Unknown scene {scene['mode']}")
    return length


def subtitles(words, duration):
    def stamp(t):
        minutes, ms = divmod(round(t * 1000), 60000)
        hours, minutes = divmod(minutes, 60)
        return f"{hours:02}:{minutes:02}:{ms // 1000:02},{ms % 1000:03}"

    cues, line = [], []
    for i, w in enumerate(words):
        line.append(w)
        following = words[i + 1]["start"] if i + 1 < len(words) else duration
        if following > w["start"] and (
            len(line) >= 9
            or w["text"].endswith((".", "?", "!"))
            or following - w["end"] > 0.5
            or i + 1 == len(words)
        ):
            end = min(following, max(w["end"] + 0.15, w["start"] + 0.1))
            content = " ".join(item["text"] for item in line)
            cues.append(
                f"{len(cues) + 1}\n{stamp(line[0]['start'])} --> {stamp(end)}\n{content}\n\n"
            )
            line = []
    return "".join(cues)


def cue_cards(plan, duration):
    """Anchor ordered labels to speech, interpolating any gaps between matches."""
    for i, scene in enumerate(plan["scenes"]):
        labels = scene["labels"]
        if scene["mode"] not in ("cards", "timeline", "cta") or len(labels) < 2:
            continue
        start = scene["start"]
        end = plan["scenes"][i + 1]["start"] if i + 1 < len(plan["scenes"]) else duration
        local = [w for w in plan["words"] if start <= w["start"] < end]
        anchors = {0: 0.0}
        previous = 0.0
        for j, label in enumerate(labels[1:], 1):
            tokens = set(label.casefold().split())
            match = next(
                (
                    w["start"] - start
                    for w in local
                    if w["text"].casefold().strip(".,?!:;") in tokens
                    and w["start"] - start > previous + 0.12
                ),
                None,
            )
            if match is not None:
                anchors[j] = previous = match
        anchors[len(labels)] = end - start
        scene["cues"] = np.interp(
            range(len(labels)), list(anchors), list(anchors.values())
        ).tolist()
