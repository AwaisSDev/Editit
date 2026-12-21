"""Build an editable speech cut or a continuous music showcase."""

import argparse
import bisect
import json
import os
import subprocess as sp
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

import effects_reel
import graphics
import sfx
import showcase
import timeline
from timeline import FPS, RATE, STEP

CHECK = Path(__file__).parent / "node_modules/ffmpeg-skill/scripts/check.py"
FF = ["ffmpeg", "-v", "error", "-nostdin", "-threads", "2", "-filter_threads", "1"]


def decode(path, offset=0, seconds=None, channels=1):
    limit = [] if seconds is None else ["-t", str(seconds)]
    data = sp.check_output(
        FF
        + [
            "-ss",
            str(offset),
            "-i",
            str(path.resolve()),
            *limit,
            "-map",
            "0:a:0",
            "-ac",
            str(channels),
            "-ar",
            str(RATE),
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(data, "<f4").copy()


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def speech(args, folder):
    samples = decode(args.source)
    frames = len(samples) // STEP
    if frames < FPS:
        raise ValueError("Use a take with at least a second of speech")
    if args.plan:
        plan = read(args.plan)
    else:
        words = (
            read(args.words)
            if args.words
            else timeline.transcribe(samples, args.model, args.language)
        )
        if not words:
            raise ValueError("No speech detected. Supply --words or use --tracks for music")
        cuts = timeline.ranges(samples, words, not args.keep_pauses)
        words = timeline.retime(words, cuts)
        if not words:
            raise ValueError("No words within this recording")
        duration = sum(b - a for a, b in cuts) / FPS
        scenes = timeline.scenes(words, duration, args.style, args.title, args.labels, args.cta)
        for scene in scenes:
            if scene["mode"] in ("timeline", "cards", "cta"):
                scene["assets"] = args.assets
        plan = dict(cuts=cuts, scenes=scenes, words=words)
    duration = timeline.validate(plan, frames)
    timeline.cue_cards(plan, duration)
    if not args.no_sfx:
        selection = args.sfx_bank
        if selection == "auto" and "sounds" in plan:
            selection = plan.get("bank", "synth")
        sounds = sfx.bank(selection)
        reel = "Single Click" in sounds
        plan["bank"] = "reel" if reel else "synth"
        if "sounds" not in plan or args.sfx_bank != "auto":
            plan["sounds"] = sfx.events(plan["scenes"], reel)
    (folder / "plan.json").write_text(
        json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf8"
    )
    parts = []
    for a, b in plan["cuts"]:
        part = samples[a * STEP : b * STEP].copy()
        ramp = np.linspace(0, 1, 240)
        part[:240] *= ramp
        part[-240:] *= ramp[::-1]
        parts.append(part)
    voice = np.concatenate(parts)
    if not args.no_sfx:
        sfx.mix(voice, plan["sounds"], sounds)
    return plan, voice


def frames_from(path, cuts, loop, height, fps=FPS):
    options = ["-stream_loop", "-1"] if loop else []
    # PPM carries the actual dimensions after phone rotation and scaling.
    command = (
        FF
        + options
        + [
            "-i",
            str(path.resolve()),
            "-an",
            "-vf",
            f"fps={fps},tpad=stop_mode=clone:stop_duration=0.1,"
            f"scale='min(iw,{height})':'min(ih,{height})':force_original_aspect_ratio=decrease",
            "-frames:v",
            str(cuts[-1][1]),
            "-c:v",
            "ppm",
            "-threads",
            "1",
            "-f",
            "image2pipe",
            "-",
        ]
    )
    with sp.Popen(command, stdout=sp.PIPE) as stream:
        index = 0
        try:
            for a, b in cuts:
                while index < b:
                    if stream.stdout.readline() != b"P6\n":
                        raise ValueError("Video ended before audio. Check source track lengths.")
                    w, h = map(int, stream.stdout.readline().split())
                    if stream.stdout.readline() != b"255\n":
                        raise ValueError("Expected 8-bit PPM")
                    data = stream.stdout.read(w * h * 3)
                    if index >= a:
                        yield Image.frombytes("RGB", (w, h), data)
                    index += 1
            if stream.wait():
                raise RuntimeError("Source decode failed")
        finally:
            if stream.poll() is None:
                stream.terminate()


def speech_frame(frame, plan, times, t, framing, width):
    scenes, words = plan["scenes"], plan["words"]
    si = bisect.bisect_right(times[0], t) - 1
    wi = bisect.bisect_right(times[1], t) - 1
    scene = scenes[si]
    caption, since = "", 0
    if wi >= 0 and t <= words[wi]["end"] + 0.12:
        first = bisect.bisect_left(times[1], words[wi]["start"])
        caption = " ".join(w["text"] for w in words[first : wi + 1])
        since = t - words[wi]["start"]
    return graphics.compose(
        frame,
        scene,
        t - scene["start"],
        times[0][si + 1] - scene["start"],
        caption,
        since,
        framing,
        width,
    )


def render(args, folder, plan, pcm, tiles):
    width, height = (720, 1280) if args.preview else (1080, 1920)
    sub_input, sub_output = [], []
    fps = 25 if args.sfx_reel == "glow" else (30 if tiles else FPS)
    if tiles:
        cuts = [[0, round(len(pcm) * fps / RATE)]]
    else:
        cuts = plan["cuts"]
        if plan["words"]:
            srt = folder / "captions.srt"
            srt.write_text(timeline.subtitles(plan["words"], len(pcm) / RATE), encoding="utf8")
            tag = {
                "en": "eng",
                "de": "deu",
                "fr": "fra",
                "es": "spa",
                "ur": "urd",
                "hi": "hin",
                "pt": "por",
                "it": "ita",
                "ja": "jpn",
                "ar": "ara",
            }.get(args.language, "und")
            sub_input = ["-i", str(srt)]
            sub_output = [
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-map",
                "2:s",
                "-c:s",
                "mov_text",
                "-metadata:s:s:0",
                f"language={tag}",
                "-disposition:s:0",
                "0",
            ]
        times = (
            [s["start"] for s in plan["scenes"]] + [len(pcm) / RATE],
            [w["start"] for w in plan["words"]],
        )
    framing = tuple(args.focus)
    if args.bed:
        music = decode(args.bed, seconds=len(pcm) / RATE)
        if not len(music):
            raise ValueError("Music file is empty")
        bed = np.resize(music, len(pcm)) * (0.1 * np.std(pcm) / max(0.001, np.std(music)))
        pcm += bed[:, None] if tiles else bed
    with TemporaryDirectory(dir=folder) as tmp:
        track, movie = Path(tmp) / "mix.raw", Path(tmp) / "render.mp4"
        pcm.astype("<f4").tofile(track)
        command = FF + [
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{width}x{height}",
            "-r",
            str(fps),
            "-i",
            "-",
            "-f",
            "f32le",
            "-ar",
            str(RATE),
            "-ac",
            "2" if tiles else "1",
            "-i",
            str(track),
            *sub_input,
            *sub_output,
            "-vf",
            "scale=out_color_matrix=bt709,format=yuv420p",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-af",
            (
                "alimiter=limit=0.32:attack=3:release=55:latency=1,loudnorm=I=-14:LRA=7:TP=-1.8"
                if args.sfx_reel
                else "loudnorm=I=-15:LRA=7:TP=-1.5"
            ),
            "-ar",
            "48000",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            str(movie),
        ]
        with sp.Popen(command, stdin=sp.PIPE) as enc:
            for i, frame in enumerate(frames_from(args.source, cuts, bool(tiles), height, fps)):
                if args.sfx_reel:
                    image = effects_reel.compose(frame, tiles, i / fps, framing, width, args)
                elif tiles:
                    image = showcase.compose(frame, tiles, i / fps, framing, width)
                else:
                    image = speech_frame(frame, plan, times, i / fps, framing, width)
                enc.stdin.write(image.tobytes())
        if enc.returncode:
            raise RuntimeError("FFmpeg encode failed")
        metadata = json.loads(
            sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", movie])
        )
        streams = {s["codec_type"]: s for s in metadata["streams"]}
        if not {"audio", "video"} <= streams.keys() or any(
            abs(float(s["duration"]) - len(pcm) / RATE) > 0.1
            for s in (streams["video"], streams["audio"])
        ):
            raise ValueError("Render failed duration or stream check")
        movie.replace(folder / "final.mp4")
    if CHECK.exists():
        result = sp.run(
            [sys.executable, CHECK, folder / "final.mp4", "--platform", "reels", "--json"],
            check=False,
            stdout=sp.PIPE,
        )
        (folder / "check.json").write_bytes(result.stdout)
        if result.returncode:
            raise RuntimeError(f"Render saved. Review {folder}/check.json before posting.")
    else:
        print(
            "Run npm ci --ignore-scripts for the extra ffmpeg-skill Reels check.", file=sys.stderr
        )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--out", type=Path, help="New directory, defaults to output/<source stem>")
    p.add_argument("--style", choices=["timeline", "diamond"], default="timeline")
    p.add_argument("--title", help="Use | to break the headline across two lines")
    p.add_argument("--labels", nargs="+", default=[])
    p.add_argument("--assets", nargs="+", default=[], help="Ordered image paths for cards")
    p.add_argument("--cta", help="Closing call to action")
    p.add_argument("--focus", nargs=2, type=float, default=[0.5, 0.24], metavar=("X", "Y"))
    p.add_argument(
        "--model",
        default=os.getenv(
            "EDITIT_MODEL", "models/tiny.en" if Path("models/tiny.en").is_dir() else "base.en"
        ),
    )
    p.add_argument("--language", default="en")
    p.add_argument("--keep-pauses", action="store_true")
    p.add_argument("--bed", type=Path, help="Optional quiet music under speech")
    p.add_argument("--preview", action="store_true", help="Render 720p instead of 1080p")
    p.add_argument("--plan-only", action="store_true")
    p.add_argument(
        "--sfx-bank",
        choices=["auto", "synth", "reel"],
        default="auto",
        help="Choose a bank and regenerate default sound cues",
    )
    p.add_argument("--no-sfx", action="store_true", help="Skip automatic speech edit accents")
    group = p.add_mutually_exclusive_group()
    group.add_argument(
        "--sfx-reel",
        choices=["glow", "grid"],
        help="Showcase synthesized sound effects over footage",
    )
    group.add_argument("--tracks", type=Path, help="Music showcase JSON, replaces source audio")
    group.add_argument("--plan", type=Path, help="Render a corrected plan.json")
    group.add_argument("--words", type=Path, help="Use source word JSON instead of running Whisper")
    args = p.parse_args()
    if not args.source.is_file():
        p.error(f"File missing: {args.source}")
    if len(args.labels) > 4 or len(args.assets) > 4 or not all(0 <= v <= 1 for v in args.focus):
        p.error("Use up to four labels/images and focus coordinates in [0,1]")
    if args.sfx_reel and (args.plan_only or args.no_sfx):
        p.error("The SFX showcase requires sound and video rendering")
    if args.tracks and (args.plan_only or args.bed):
        p.error("--tracks uses its own soundtrack and requires rendering")
    folder = (args.out or Path("output") / args.source.stem).resolve()
    if folder.exists() and any(folder.iterdir()):
        p.error("Output directory must be empty. Choose a new --out folder.")
    folder.mkdir(parents=True, exist_ok=True)
    plan = tiles = None
    if args.sfx_reel:
        pcm, tiles = effects_reel.prepare(args.sfx_reel, sfx.bank(args.sfx_bank))
    elif args.tracks:
        pcm, tiles = showcase.prepare(read(args.tracks), decode)
    else:
        plan, pcm = speech(args, folder)
    if not args.plan_only:
        render(args, folder, plan, pcm, tiles)
    print(folder / ("plan.json" if args.plan_only else "final.mp4"))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, KeyError, sp.CalledProcessError) as error:
        sys.exit(f"Editit: {error}")
