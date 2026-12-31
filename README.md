# Editit

Turn one spoken take into a vertical explainer, or make a music sampler over a continuous shot. Editit runs on your machine. No API key is required.

[Read the seven Reel breakdowns, with timestamps and song labels](EDITING.md)

[How to make hooks, one layer at a time](HOOKS.md)

[How to write a script with rhythm](SCRIPTS.md)

[What to take from the Edit Kit](EDIT-KIT.md)

## First edit

Use Python 3.11 or 3.12, FFmpeg 6+ with ffprobe and libx264, Node.js 18+ with npm, and a bold sans and italic serif font. On Ubuntu install `ffmpeg python3-venv npm fontconfig fonts-dejavu-core fonts-liberation`. On macOS use `brew install ffmpeg node fontconfig`. You can set `EDITIT_BOLD` and `EDITIT_SERIF` to local TTF files.

```sh
git clone https://github.com/AwaisSDev/Editit.git
cd Editit
sh setup.sh
# Put your recording in input/take.mp4
.venv/bin/python editit.py input/take.mp4
```

Open **output/take/final.mp4**. The first speech run downloads the English Whisper model from Hugging Face. Subsequent runs use the cache. Use `--model tiny.en` for speed, `--model small --language es` for Spanish, or pass a local faster-whisper model directory. A local `models/tiny.en/` takes precedence over the normal base.en default. Audio and video stay local in the CLI. Use a new `--out` directory for each pass.

With Codex, open the repository and try this prompt after setup.

> Use $editit on input/take.mp4. Turn the explanation into a four-part breakdown. Put the screenshots from input/ on the points they prove, correct names against the audio and show me the finished Reel.

The [project skill](.agents/skills/editit/SKILL.md) gives Codex an editorial pass over the transcript and visuals. A plain CLI run uses local AI speech recognition and rule-based scene selection. It picks keywords for missing titles and labels. Supply your own for more precise language.

## Graph paper and Reel audio

A stationary charcoal square grid now sits behind the graphic scenes. To use the first preview's dots on a scene, set `"background": "dots"` in its plan entry.

[Sound selection, WAV placement and exact word timings](SOUND-DESIGN.md)

The WAVs stay in the ignored `input/reel-sfx/` directory. Extract the private audio ZIP at the repository root or run the command below with your local copies of the two references. Use footage and sounds you have permission to use.

```sh
.venv/bin/python extract_reels.py input/Dd3r5DyxYxX.mp4 input/DgQRhV_yuKl.mp4
```

The editor detects the folder on new edits. Without it, Editit generates effects locally. Existing plans retain their original sound bank. Pass `--sfx-bank reel` or `--sfx-bank synth` to regenerate cues with a specific bank.

## Five styles

**Timeline** opens on cards, cuts to the speaker and moves a red marker through the comparison. The highlight follows spoken labels in order. Missing cues are spaced between matched words. Use one to four labels and optional PNG or JPEG examples in matching order. Images are center-cropped. With no images, the renderer draws numbered cards.

```sh
.venv/bin/python editit.py input/take.mp4 --style timeline \
  --title 'What Changed|In My Workflow' --labels Before After \
  --assets input/before.png input/after.png --out output/comparison
```

**Diamond** introduces four concepts with a glowing diagram. It returns between face and example shots. Use a vertical bar for the headline break. Add a closing prompt if you have one. An optional music bed loops below the voice.

```sh
.venv/bin/python editit.py input/take.mp4 --style diamond \
  --title 'Four Parts Of|A Great Demo' --labels Hook Process Proof Action \
  --cta 'Save This|Checklist' --bed input/music.wav --out output/framework
```

**Music showcase** replaces the camera audio with your tracks. A fixed playhead follows scrolling stereo-style waveform tiles. Shorter footage loops. Save a list like this in `input/tracks.json`. File paths are relative to the working directory. Use music you have permission to publish.

```json
[
  {"file":"input/one.wav","title":"First Light","mood":"Bright","offset":10,"seconds":2.4},
  {"file":"input/two.mp3","title":"Night Drive","mood":"Calm","offset":4,"seconds":2.4}
]
```

```sh
.venv/bin/python editit.py input/desk.mp4 --tracks input/tracks.json --out output/songs
```

**Sound effects** work two ways. In speech mode, card highlights get a click, a short whoosh leads into new graphics, and a low impact or chime marks a diagram or closing prompt. Use `--no-sfx` for voice alone. In plan.json, edit the `sounds` list to change a cue. For example, `{"at":2.5,"name":"Shine","db":-12}` starts a chime at 2.5 edited seconds with its peak 12 dB below speech RMS. Delete the entire key to regenerate timings from the revised scenes. Use an empty list to mute all accents.

The two standalone modes replace the camera audio. **Glow** demonstrates twelve effects under a luminous playhead. **Grid** cuts from the source to five short demonstrations with click-timed words and tiled reveals. Use four optional image assets for the grid, or leave them off to use the source footage. Both modes accept `--title`, `--cta` and `--bed`.

```sh
.venv/bin/python editit.py input/take.mp4 --sfx-reel glow --out output/glow
.venv/bin/python editit.py input/take.mp4 --sfx-reel grid --out output/grid
.venv/bin/python sfx.py output/effects
```

The last command writes 14 original, synthesized 48 kHz WAVs to a new folder. Synthesized names are Pixel talk, Flash, Impact, Scan, Radio, Data, Riser, Counter, Ratchet, Shutter, Shine, Whoosh, Click and Charge. The sampler uses a selection of these. No commercial pack is required.

## Fine-tune an edit

```sh
.venv/bin/python editit.py input/take.mp4 --style diamond --plan-only --out output/draft
# Revise output/draft/plan.json in your editor
.venv/bin/python editit.py input/take.mp4 --plan output/draft/plan.json --out output/revision
```

- `cuts` are inclusive start and exclusive end frame pairs on a 24 fps source clock. By default a pause needs at least half a second below −36 dBFS outside detected words. Editit leaves 125 ms on either side of an internal pause. Use `--keep-pauses` for deliberate silence.
- `words` and `scenes` use **edited seconds**. If changing cuts, retime these too. Alternatively supply `--words input/words.json` with source timestamps such as `[{"start":0.1,"end":0.6,"text":"Hello"}]` to skip transcription and rebuild the cut.
- Each scene starts at `start` and ends at the next scene. Use `face`, `cards`, `timeline`, `diamond` or `cta` for `mode`. Edit `title`, `labels`, and `assets` per scene. Set `active` to 1–4 for lit diamond facets. The first scene starts at zero.
- Start with a centered presenter in a medium shot. Adjust `--focus 0.5 0.24` to move the crop in available horizontal and vertical space. A value of 0 favors left or top and 1 favors right or bottom. Framing is fixed. Check the inset before posting.
- Output is H.264/AAC at 1080×1920, 24 fps for speech, 25 fps for glow and 30 fps for grid and music. Use `--preview` for 720×1280. Graphics use a 720-wide design grid. Speech exports include visible word captions, selectable phrase subtitles and a separate SRT. Check names, timing, contrast and crop before posting.

## Tooling and verification

[FFmpeg](https://ffmpeg.org/) decodes, mixes and encodes. [Faster Whisper](https://github.com/SYSTRAN/faster-whisper) supplies word timings. Pillow draws the graphics. Every export checks audio/video duration and streams. The pinned [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) checker from the reference list runs on the final MP4 and writes `check.json`. Preview resolution and missing subtitles on instrumental samplers can trigger warnings. A failed platform check leaves the render available for review.

For a future video reference, [rea-video](https://github.com/JuneYaooo/rea-video) can produce a separate shot breakdown. For custom HTML motion scenes see [HyperFrames](https://github.com/heygen-com/hyperframes). These are optional tools outside the default installation. No original Instagram media, songs or account credentials are bundled.

Run `.venv/bin/python -m unittest -v` to test timing, layouts, captions and soundtrack handling. Keep private material under the ignored input/ and output/ folders.
