"""The same refresh indication serves three different stopping rules."""

from itertools import chain, repeat
from pathlib import Path
import runpy
import unittest

model = runpy.run_path(Path(__file__).resolve().parents[1] /
                       "experiments/at-refresh-beep/refresh_beep.py")
poll, rate_samples, verdict, waitf = (model[k] for k in ("poll", "rate_samples", "verdict", "waitf"))


class RefreshTests(unittest.TestCase):
    def test_early_checkpoint_shares_one_counter(self):
        self.assertEqual(poll([0x13, 0x23], 9), (2, 65534))
        for level in (0, 16):
            self.assertEqual(poll(repeat(level), 9), (65536, 0))
        for zeros, remainder in [(65533, 1), (65534, 0)]:
            self.assertEqual(poll(chain(repeat(0, zeros), [16, 0]), 9),
                             (zeros + 2, remainder))

    def test_256_pairs_with_four_reads_per_level(self):
        samples = [0, 0, 0, 16, 16, 16, 16, 0] * 256
        self.assertEqual(list(rate_samples(2048)), samples)
        reads, cx = poll(samples, 0x11)
        self.assertEqual((reads, cx), (2048, 0xF800))
        self.assertEqual(verdict("June", cx), "beep")
        self.assertEqual(verdict("November", cx), "pass")

    def test_inclusive_limits(self):
        for total in model["TRIALS"]:
            reads, cx = poll(rate_samples(total), 0x11)
            self.assertEqual((reads, cx), (total, 65536 - total))
            for version, upper in [("June", 1881), ("November", 2560)]:
                self.assertEqual(verdict(version, cx) == "pass", 1539 <= total <= upper)

    def test_waitf_masks_input_but_keeps_initial_ah(self):
        self.assertEqual(waitf(2, 0, [3, 19, 16, 0]), 4)
        self.assertEqual(waitf(1, 32, [0]), 1)
        self.assertIsNone(waitf(2, 32, repeat(0, 65536)))
        self.assertIsNone(waitf(1, 0, repeat(3, 65536)))

    def test_zero_count_wraps(self):
        self.assertEqual(waitf(0, 0, [16, 0] * 32768), 65536)

    def test_speaker_and_quiet_periods(self):
        sequence = model["SEQUENCE"]
        self.assertEqual([(divisor, n * cx) for _, divisor, n, cx in sequence],
                         [(1280, 115920), (None, 1035), (None, 49715), (1208, 18630),
                          (None, 1035), (None, 33144), (None, 33144)])
        self.assertAlmostEqual(model["nominal_ms"](49715), 749.987, places=3)
        self.assertAlmostEqual(model["nominal_ms"](50750), 765.601, places=3)


if __name__ == "__main__":
    unittest.main()
