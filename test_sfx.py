import unittest
from argparse import Namespace

import numpy as np
from PIL import Image

import effects_reel
import sfx
from timeline import RATE


class SoundTests(unittest.TestCase):
    def test_bank(self):
        self.assertEqual(len(sfx.library()), 14)
        for sample in sfx.library().values():
            self.assertEqual(sample.ndim, 1)
            self.assertTrue(np.isfinite(sample).all())
            self.assertAlmostEqual(float(np.max(abs(sample))), 1)

    def test_cue_timing_and_boundary(self):
        cues = sfx.events(
            [{"mode": "face", "start": 0}, {"mode": "timeline", "start": 1, "cues": [0, 0.5]}]
        )
        self.assertEqual([c["at"] for c in cues], [0.79, 1, 1.5])
        samples = np.linspace(-0.1, 0.1, 2 * RATE, dtype="f")
        before = samples.copy()
        sfx.mix(samples, cues + [{"at": 1.99, "name": "Shine"}])
        self.assertEqual(samples.shape, before.shape)
        self.assertTrue(np.array_equal(samples[: RATE // 2], before[: RATE // 2]))
        self.assertFalse(np.array_equal(samples, before))
        with self.assertRaises(ValueError):
            sfx.mix(samples, [{"at": -1, "name": "Shine"}])

    def test_sampler(self):
        frame = Image.new("RGB", (360, 640), "navy")
        for style, seconds in [("glow", 19.6), ("grid", 8.55)]:
            audio, tiles = effects_reel.prepare(style)
            self.assertEqual(audio.shape, (round(RATE * seconds), 2))
            args = Namespace(sfx_reel=style, title=None, cta=None, assets=[])
            for t in [0, 4.1, 6.5, seconds - 0.1]:
                out = effects_reel.compose(frame, tiles, t, (0.5, 0.24), 720, args)
                self.assertEqual(out.size, (720, 1280))
                self.assertEqual(out.mode, "RGB")
