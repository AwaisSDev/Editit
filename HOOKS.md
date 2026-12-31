# How to make hooks

A hook is the first line of the video. Its job is to put a question in the viewer's head that only the rest of the video answers. Start with a plain line, then add one layer at a time until the question is hard to leave.

## The layer method

Taken from [this Reel by Robert McKeaveney](https://www.instagram.com/reel/DgB81DrOExl/) (20.2 s, 9:16, 60 fps). The post description sums it up as "Good hook = adding layers to strengthen question". The creator says the same hook five times, stronger each time, then closes with a follow prompt.

| Time | On-screen label | Spoken line | Views shown | What the layer adds |
| --- | --- | --- | --- | --- |
| 0–1.2 s | Basic value hook | "How to make a good hook." | 100 | The topic. Useful, but nothing is at stake. |
| 1.2–2.9 s | adding bold claim | "This is the best way to make a good hook." | 1,003 | A position the viewer can doubt. *Is it really the best?* |
| 2.9–6.0 s | bold claim + payoff | "This is the best way to make a hook people never scroll past." | 10.2K | The result. "Good" becomes something you can picture. |
| 6.0–9.4 s | numbered claim + payoff | "These are the 3 best ways to make a hook people never scroll past." | 108K | A count. The viewer knows the size of the answer and wants the full set. |
| 9.4–14.2 s | credibility + numbered claim + payoff | "I tested 30 hooks and these are the 3 things that make a hook impossible to scroll past." | 1M | A reason to believe it. The work was done for the viewer. |
| 14.2–20.2 s | turns you into a follower | "There's one thing you can do in the next 2 seconds to make better hooks, and that's following the best marketer in the world." | 10.2M | The call to action, written as a hook. One small step, a deadline, and the answer held to the end. |

The labels, lines and view counts are what the Reel shows. The last column is our reading. The counts climb roughly tenfold per step and the Reel gives no source for them, so treat them as an illustration of the idea, not as test results.

## Write your own

Fill in one line per layer. Keep each version so you can hear what the new layer does.

1. **Topic** — How to `[do the thing]`.
2. **Bold claim** — This is the `[best / fastest / only]` way to `[do the thing]`.
3. **Payoff** — This is the `[best]` way to `[get a result the viewer can picture]`.
4. **Number** — These are the `[3]` `[best ways]` to `[get that result]`.
5. **Credibility** — I `[tested / built / spent / reviewed]` `[real amount]` and these are the `[3]` things that `[get that result]`.

A worked example with placeholder facts:

| Layer | Line |
| --- | --- |
| Topic | How to edit Reels. |
| + Bold claim | This is the fastest way to edit Reels. |
| + Payoff | This is the fastest way to edit a Reel people finish. |
| + Number | These are the 3 fastest ways to edit a Reel people finish. |
| + Credibility | I edited 50 Reels and these are the 3 cuts that make people finish. |

For the closing prompt, reuse the last pattern: "There's one thing you can do in the next `[short time]` to `[get the result]`, and that's `[action]`."

## Check it before you record

- **Say only what is true.** Swap in your own number and your own proof. If you have no proof yet, stop at layer 4. A made-up "I tested 30" costs you the viewer's trust.
- **Pay it off.** If the hook says three things, show three things. The Reel itself never lists its three because it is only demonstrating hooks. A normal video has to deliver.
- **Make the result visible.** "People never scroll past" beats "good". Replace any adjective you cannot film.
- **Cut every word that adds no layer.** The strongest version here runs 4.8 s, four times as long as the first. Added length has to earn its place.
- **Start on the first word.** The Reel has no greeting or intro.

## How the Reel is edited

- One seated medium shot throughout, with the same framing and light. Because the picture stays still, the changing line is what you notice.
- A straight cut at each new version. The label and view count change on the same cut.
- Three text zones that never move: the layer label above the head, the view count just under it, and captions of one to four words on the chest.
- Hands carry the emphasis, including raised fingers on the numbered versions.
- The profile card appears above the label at about 18.3 s, as the creator points up and says "following".

Next, [write the rest of the script](SCRIPTS.md) so the voice keeps its rhythm after the hook.

## Use it in Editit

- **Pick the hook by ear.** Record all five versions back to back, listen, and keep the strongest true one as the opening of your take.
- **Put the hook on screen.** Set `--title` to a short form of it, with `|` for the line break. Titles show on graphic scenes. A `face` scene shows only captions.
- **Match the labels to the number.** If the hook promises three things, give `--labels` those three so the cards show the viewer the full set.

```sh
.venv/bin/python editit.py input/take.mp4 --style timeline \
  --title '3 Cuts That Make|People Finish' --labels Opening Middle Ending \
  --out output/hook
```

- **Rebuild the ladder itself** by making one `cards` scene per version in `plan.json`. Start each scene on the first word of that version, and put the layer name in `title` and the layers so far in `labels`. Four labels is the maximum. The presenter sits in the lower inset instead of filling the frame, and view counts need your own image in `assets`.

```json
{"start": 9.4, "mode": "cards", "title": "Credibility|+ Number + Payoff", "labels": ["Claim", "Payoff", "Number", "Proof"], "assets": []}
```
