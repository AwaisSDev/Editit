# What to take from the Edit Kit

The original Edit Kit is a pack of 41 Claude Code skills for making videos from a prompt. The core is by Sahil Sharma (MIT) and most of the rest is open-source work by other authors. Editit does not need it to run. A copy, with [credits and a list of what was left out](edit-kit/README.md), is in the [edit-kit](edit-kit) folder. This guide covers the editing rules worth borrowing, what each part of the kit does, and what to know before you install your own copy.

These notes come from reading the kit's documents and scripts. The kit itself has not been run or tested here.

## Rules worth using in every edit

**Beats**

- Put the strongest line first, with a bold claim or giant word on screen by 1.5 s. Start captions on the first word. See [How to make hooks](HOOKS.md).
- In a vertical video, change something every 1.5–3 s: a card, a key word, a slow zoom or a real screenshot.
- Every visual has to match the exact words being said. Use your own screenshot before an invented card. If nothing fits, stay on the speaker.
- Save zooms for lines that matter, about 4–6 a minute. Ease in, hold, ease out.
- End on a finished thought or a call to action, never halfway through a word.

**What to show when the speaker says it**

| Words | Visual |
| --- | --- |
| A list | A checklist where each tick lands on its word |
| "Not this" or a mistake | A red cross, or a line through the word |
| A number | A counter that rolls up to it. Real numbers only. |
| "Everyone says" | Real posts, with permission and private details removed |
| A client conversation | A chat screen |
| "You can make this too" | The speaker shrinks to a corner while examples play |
| Progress or steps | A bar or numbered steps that fill in |

**Placement and type**

- Keep graphics off the face and mouth. Check at the tightest zoom, not the widest.
- On a 1080×1920 frame, the kit keeps text inside x 150–930 and y 210–1530, clear of app buttons.
- Use one accent color for key words and save red for negatives.
- Group captions by phrase. Start a new group at a pause of half a second, at the end of a sentence, or after six words or 2.5 s.
- No accent color yet? Pick the one opposite the room light: icy blue for a red room, amber for a blue room.

**Cuts and movement**

- The way one shot leaves decides how the next arrives: same axis, same direction, similar speed.
- That includes zooms. If a shot leaves by growing, the next should also grow into place.
- Hold still for a moment before the biggest reveal.

**Sound**

- Time a sound to the moment of impact, when the card lands or the cut happens, not when the movement starts. [Sound design](SOUND-DESIGN.md) lists the lead time for each clip.
- Leave at least a quarter of a second between effects, and vary them so none repeats back to back.
- Keep music well under the voice. The kit uses 24 dB.

**Final check**

- [ ] Look at a frame 0.3 s after each graphic appears and one in the middle of each scene.
- [ ] Nothing covers the face, and captions read clearly on the background.
- [ ] No two neighboring scenes look the same.
- [ ] No invented numbers and no leftover watermarks.
- [ ] Listen once all the way through. The voice is always the loudest thing.

## Where Editit differs

| | Edit Kit | Editit |
| --- | --- | --- |
| Loudness | −14 LUFS | −15 LUFS for speech |
| Effect level | Peak at −17 dBFS | Set per cue with `db`, relative to the voice |
| Frame rate | 30 fps | 24 fps for speech |
| Zooms | Eased zooms on chosen lines | One slow push across each `face` scene |
| Captions | Serif lead words with one large key word | One word at a time, plus an SRT |
| Headline height | Nothing above y 210 | Headlines sit at about y 175, above the kit's safe area. Check them against the app's interface before posting. |

Lists, steps and comparisons map onto Editit's `cards` and `timeline` scenes, with real screenshots in `assets`. Counters, chat screens, picture-in-picture, word-behind-subject and camera-matched cuts need the kit or a manual edit.

## What is in the kit

| You want | Skill |
| --- | --- |
| One starting point that picks the rest | `/edit`, then `/director` |
| A vertical Reel from talking footage | `/reels` |
| A 16:9 YouTube edit | `/youtube` |
| A product promo with no footage | `/saas`, `/product-launch-video` |
| An explainer from text | `/faceless-explainer`, `/vox-director` |
| Captions or graphics over an existing clip | `/embedded-captions`, `/talking-head-recut` |
| A video cut to music | `/music-to-video` |
| A hand-made look | `/whiteboard`, `/paper-cutout`, `/crayon-storybook`, `/painted-animation`, `/pixel-art`, `/anime-cel` |
| The look of a reference video | `/video-clone` |
| Product shots and 3D | `/video-shotcraft`, `/blender-product-film`, `/threejs-animation` |
| Transitions and motion rules | `/motion-doctrine`, `/cut-the-curve`, `/seam-craft` |
| Colors, sound and final checks | `/theme`, `/sound`, `/qa` |

The 11 styles are Creator Explainer, SaaS, Motion Graphics Explainer, Vox, Ali Abdaal, Real Estate, Construction, Gadzhi, Bold Impact, Podcast and Finance. The names describe a look. The kit is not affiliated with those creators.

## Before you install it

1. You need Claude Code, Node.js 22 or newer, FFmpeg, and Python 3.9 or newer with Pillow and NumPy.
2. Open the [edit-kit](edit-kit) folder and follow `START HERE.txt`. The installer copies the skills into `~/.claude/skills`, so they load in all your projects. Skills with the same name are moved to a backup folder first.
3. Run the self-test it includes. It renders a three-second video and reports what is missing.
4. Restart Claude Code and type `/edit`.

Things to know first:

- **Missing helpers.** Several skills send you to `/hyperframes` or `/hyperframes-core`. Those are not part of the kit. They belong to [HyperFrames](https://github.com/heygen-com/hyperframes).
- **It goes online.** It downloads HyperFrames, fonts and animation code when first used.
- **Possible cost.** `/vox-director` needs a paid Atlas Cloud key. Ask for a cost before any run that uses one.
- **Language.** Much of `/video-clone`, `/video-shotcraft` and `/blender-product-film` is written in Chinese.
- **Extra software.** `/blender-product-film` needs Blender, ideally with a strong graphics card.

## Rights

- Keep the kit's `LICENSE`, `CREDITS.md` and `licenses` folder with any copy you share. The parts use MIT and Apache 2.0.
- **The sounds are not in this repository.** In the original zip, `/video-shotcraft` carries 149 effects and 5 music tracks, which its notes list as coming from Mixkit. The notes say a few cannot be traced and must be checked before commercial use. Get sounds from the source, or use the effects Editit generates.
- The AWS and PackyCode logos in that skill are trademarks and are not covered by its license. Do not reuse them in your own work.
- `/camera-arc` is included, but the kit's credits do not name its author or license. Check before you reuse it elsewhere.
