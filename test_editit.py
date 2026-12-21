import unittest

import numpy as np
from PIL import Image

import graphics
import showcase
import timeline as tl


class TimelineTests(unittest.TestCase):
    def test_source_pause_retimed_without_clipping_words(self):
        samples = np.ones(tl.RATE * 3, dtype="f")
        samples[tl.RATE : 2 * tl.RATE] = 0
        words = [{"start": 0, "end": 1, "text": "One"}, {"start": 2, "end": 2.9, "text": "Two"}]
        cuts = tl.ranges(samples, words, True)
        self.assertEqual(cuts, [[0, 27], [45, 72]])
        self.assertEqual(tl.retime(words, cuts)[1]["start"], 1.25)
        self.assertEqual(tl.ranges(samples, words, False), [[0, 72]])
        words[0]["end"] = 1.75
        self.assertEqual(tl.ranges(samples, words, True), [[0, 72]])

    def test_plan_and_subtitles(self):
        words = [
            {"start": 0, "end": 0.4, "text": "Ready?"},
            {"start": 8.5, "end": 9, "text": "Save"},
        ]
        for style in ["timeline", "diamond"]:
            scenes = tl.scenes(words, 10, style, "Edit", [], "Save this")
            self.assertEqual(scenes[-1]["start"], 8.5)
            self.assertEqual(scenes[-1]["mode"], "cta")
            plan = {"cuts": [[0, 240]], "words": words, "scenes": scenes}
            self.assertEqual(tl.validate(plan, 240), 10)
            with self.assertRaises(ValueError):
                tl.validate(plan, 205)
        self.assertIn("00:00:08,500", tl.subtitles(words, 10))

    def test_spoken_label_controls_highlight(self):
        scene = {"mode": "timeline", "start": 4, "labels": ["Hook", "Process", "Proof", "Action"]}
        words = [{"start": 7.62, "text": "proof."}, {"start": 9.16, "text": "action."}]
        tl.cue_cards({"scenes": [scene], "words": words}, 12)
        np.testing.assert_allclose(scene["cues"], [0, 1.81, 3.62, 5.16])

    def test_bad_cuts(self):
        for cuts in [[[0, 30], [20, 31]], [[0, 0]], [[0, 100]]]:
            with self.assertRaises(ValueError):
                tl.validate(
                    {"cuts": cuts, "scenes": [{"start": 0, "mode": "face"}], "words": []}, 50
                )

    def test_render_layouts(self):
        frame = Image.new("RGB", (360, 640), "green")
        for mode in ["timeline", "face", "diamond", "cards", "cta"]:
            scene = {"mode": mode, "title": "Four|Steps", "labels": ["A", "B", "C", "D"]}
            image = graphics.compose(frame, scene, 1, 3, "Now", 0.1, (0.5, 0.25), 1080)
            self.assertEqual(image.size, (1080, 1920))
            self.assertEqual(image.getpixel((540, 1800)), (0, 128, 0))

    def test_music_strip_uses_actual_lengths(self):
        def decode(path, offset, seconds, channels):
            return np.ones(round(seconds * tl.RATE) * channels, dtype="f")

        tracks = [{"file": "a.wav", "seconds": 1}, {"file": "b.wav", "seconds": 2}]
        pcm, tiles = showcase.prepare(tracks, decode)
        self.assertEqual(pcm.shape, (tl.RATE * 3, 2))
        self.assertEqual(tiles[1][1].width, 168)
        im = showcase.compose(Image.new("RGB", (360, 640)), tiles, 1, (0.5, 0.5), 1080)
        self.assertEqual(im.getpixel((540, 1200)), (255, 255, 255))


if __name__ == "__main__":
    unittest.main()
