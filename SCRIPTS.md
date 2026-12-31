# How to write the script

The [hook](HOOKS.md) gets someone to stop. The script keeps them listening. This guide covers sentence rhythm: mix long lines with very short ones so the voice never settles into one beat.

## The long, short method

Taken from [this Reel by Gin Lee](https://www.instagram.com/reel/De0mgVbtXE-/) (29.5 s, 9:16, 30 fps), who credits the idea to Kallaway. The claim is that most videos sound boring because they have no rhythm. The fix is to add short sentences, no more than five words each, between the long ones.

The Reel edits one script on screen. Word counts are ours.

| Before | Words | After | Words |
| --- | ---: | --- | ---: |
| Is it possible to study for 24 hours in a public library? | 12 | Is it possible to study for 24 hours in a public library? | 12 |
| | | **Let's find out** | **3** |
| I first have to find a local library that opens for 24 hours. | 13 | I first have to find a local library that opens for 24 hours. | 13 |
| So I searched on google maps to find one near my house | 12 | So I searched on google maps to find one near my house | 12 |
| But the problem was all the libraries closed at 10pm. | 10 | **But there was a problem** | **5** |
| | | All the libraries around me closed at 10pm. | 8 |

Two different moves are at work:

- **Add a beat.** "Let's find out" carries no new information. It gives the question a moment to land and promises an answer.
- **Split a line.** "But the problem was all the libraries closed at 10pm" gives the problem away in one breath. Splitting it into "But there was a problem" and then the detail makes the viewer wait for it.

The finished page still has two long lines in a row, so strict alternation is not the rule. Avoid a long run of similar lengths.

## Fix your own script

1. Put every sentence on its own line and count the words.
2. Mark any run of three or more long lines. That is where it will drag.
3. Break the run with a line of five words or fewer. Split an existing sentence first, and add a new line only if there is nothing to split.
4. Read it aloud. If a short line sounds like filler, cut it.

Short lines by job. These are our suggestions, apart from the two marked as coming from the Reel.

| Job | Examples |
| --- | --- |
| Open a question | Let's find out. *(Reel)* · So I tried it. |
| Turn the story | But there was a problem. *(Reel)* · Then it broke. |
| Point at the screen | Take a look. · Watch this part. |
| Land a result | It worked. · Not even close. |

Use a turn only when something really turns. "But there was a problem" needs a problem right after it.

**Joining it to a hook.** A strong layered hook is usually a long line, so follow it with a short one. With placeholder facts: "I edited 50 Reels and these are the 3 cuts that make people finish. The first is simple."

## How the Reel is edited

| Time | What you see | Why it helps |
| --- | --- | --- |
| 0–1.9 s | Presenter close-up. "Video Editor (400K+)" and a curly arrow appear above the head after about half a second. | States who is talking without spending a spoken line on it. |
| 1.9–3.6 s | Cutaway of the presenter in headphones, thinking, under the word "rhythm" | A new picture for the key idea. |
| 3.6–6.7 s | The flat script on a white page, then a red arrow | Shows the problem as evidence. |
| 6.7–9.2 s | Back to the presenter. "So do this instead" | The turn is delivered to camera. |
| 9.2–14.5 s | Same page. The lines move apart, the short ones fade in and get red boxes. A box then steps through long and short lines in time with the words. | One change at a time on a page the viewer already knows. |
| 14.5–16.9 s | Presenter. "Take a look" | Resets attention before the demo. |
| 16.9–24.7 s | Editing timeline on black with a moving playhead. Long clips sit on one track and short clips on the track below. Short lines are captioned in red. | You hear the rhythm and see it at the same time. |
| 24.7–29.5 s | Presenter, with Kallaway's profile card during the credit | Credits the source on screen. |

## Use it in Editit

- **Record the short lines as their own sentences.** Stop fully before and after each one.
- **Protect the gaps.** By default, Editit trims a detected pause of half a second or more down to about a quarter of a second. If a short line needs more air, use `--keep-pauses`, which keeps every pause in the take.
- **Cut on the short line.** In `plan.json`, start a new scene on the first word of a turn such as "But there was a problem".
- **Show a before and after page** with two single-card scenes in a row. Export each page as an image of roughly 4:5, since cards are center-cropped, and use large type. Boxes, arrows and red caption lines need to be drawn into the image. The renderer does not add them.

```json
[
  {"start": 3.6, "mode": "cards", "title": "Every Line|Sounds The Same", "labels": ["Before"], "assets": ["input/before.png"]},
  {"start": 9.2, "mode": "cards", "title": "Add Short|Lines Between", "labels": ["After"], "assets": ["input/after.png"]}
]
```
