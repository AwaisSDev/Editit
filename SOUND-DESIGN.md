# Reel effects and timing

The sample bank contains 16 cuts from two Instagram mixes. The WAVs are 48 kHz, stereo, 16-bit PCM with short edge fades and a peak near −1 dBFS. The source was already compressed by Instagram. These cuts do not include the creator's original project files or a commercial license. Check the creators' terms before publishing or redistributing their sounds.

## Make the sound land on the visual

Put the loudest hit or first useful tick on the **frame where something changes**. Subtract the lead in this table from the frame time to place the beginning of the WAV. For instance, a transition at 4.280 s needs Whoosh at 4.003 s. Let its tail run beneath the next shot. The timing offsets are editorial choices based on the waveform. The included cues.csv records source boundaries.

| Clip | Lead | Suggested move |
|---|---:|---|
| 8 Bit Talking | 22 ms | Reveal a short chat bubble in groups of characters. Stop at the end of the phrase. |
| Old Flash | 223 ms | Land the snap on a freeze frame or new diagram. |
| Cinematic Whoosh | 575 ms | Push into a new chapter. Finish the camera move on the low hit. |
| Night Vision | 58 ms | Switch from a wide view to a scan or focus overlay. |
| Nextel | 92 ms | Confirm a selection with a small checkmark. |
| Digital Text | 25 ms | Type a short heading over half a second. |
| Riser | 1,985 ms | Build up for two seconds. Reveal the result at the crest and allow the low tail to fade. |
| Counter | 24 ms | Roll a number for about 0.8 s, then hold the final value. |
| Bicycle Chain | 28 ms | Step through a rapid list or ratchet a dial forward. |
| Camera Click | 518 ms | Land the shutter on the instant a screenshot freezes. |
| Shine | 475 ms | Sweep a highlight over a result or final action. |
| Whoosh | 277 ms | Land a short slide or layout change on the accent. |
| Data U | 67 ms | Introduce a sequence of objects or a short data readout. |
| Mechanical Clicks | 23 ms | Reveal words on the seven taps below. |
| Single Click | 17 ms | Light up one card or diagram node. |
| Data Process | 61 ms | Use a staggered square-tile change or a burst of thumbnails. |

## The two references

[The first SFX Reel](https://www.instagram.com/p/Dd3r5DyxYxX/) plays twelve examples individually. Keep the title and playhead stationary, scroll the waveform from right to left, and alternate labels above and below it. Match the waveform to the actual samples. Leave small gaps so the tails stay audible.

[The second SFX Reel](https://www.instagram.com/p/DgQRhV_yuKl/) has an ongoing music bed. The last four WAVs in the table come from three audible sequences in that mix. Center-channel filtering, low-frequency reduction and short click gates reduce the music. Some bleed or thinner tone may remain. Single Click is one tap from Mechanical Clicks.

For the seven-word demonstration, place the **Mechanical Clicks** file at 3.523 s. Change the words at 3.546, 3.754, 3.964, 4.162, 4.365, 4.588 and 4.830 s. In another timeline use offsets of 23, 231, 441, 639, 842, 1065 and 1307 ms from the file start. Keep the type centered. Replace the red panel with footage on the next cut. Stagger groups of white tiles by roughly one frame at 30 fps, with the next shot visible behind them.

The later examples run into the music. The Editit grid showcase uses **Shine** for the example reset and **Whoosh** plus **Single Click** for the final change. The displayed Charge label has no clearly separable effect in the reviewed audio. Editit also offers a separate synthesized Charge in its fallback bank.

## Using the files in Editit

Unzip the pack at the repository root so the clips are in `input/reel-sfx/`. Leave their names unchanged. New speech edits use them automatically. With the samples installed, try these commands.

```sh
.venv/bin/python editit.py input/take.mp4 --style timeline --out output/take-graph
.venv/bin/python editit.py input/take.mp4 --sfx-reel grid --out output/clicks
.venv/bin/python editit.py input/take.mp4 --sfx-reel glow --out output/isolated
```

Use `--sfx-bank synth` to switch to the original generated sounds, or `--no-sfx` to mute accents in a speech edit. With an existing plan, explicitly choosing a bank regenerates the sound cues. Omit that flag to preserve custom entries. For example, set `"bank": "reel"` and replace `sounds` with the following list to accent a slide at 4.280 s and a label at 7.620 s.

```json
[
  {"at":4.003,"name":"Whoosh","db":-1},
  {"at":7.603,"name":"Single Click","db":4}
]
```

The `db` setting controls each effect's peak relative to the overall voice RMS. A brief click can peak above that average and still sit below a spoken syllable. Listen on headphones and phone speakers. Drop the effect 3–6 dB if it masks a consonant. Reserve the loudest sounds for important changes.
