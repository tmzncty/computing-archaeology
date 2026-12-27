"""Regression fixtures for the Apple II speaker bus traces."""

from pathlib import Path
import runpy
import unittest

model = runpy.run_path(Path(__file__).resolve().parents[1] /
                       "experiments/apple-ii-bell/bell.py")


class AppleBellTests(unittest.TestCase):
    def test_wait_counts_include_rts(self):
        wait = model["wait"]
        self.assertEqual([wait(n) for n in (1, 2, 12, 32, 36, 64)],
                         [23, 44, 529, 2999, 3733, 11111])
        with self.assertRaises(ValueError):
            wait(0)

    def test_monitor_repeats_only_reads(self):
        self.assertEqual(model["monitor"](), [(11666 + 546 * i, "R") for i in range(192)])

    def test_direct_access_programs(self):
        traces = model["cases"]()
        for name, op, long, short in [("Manual model", "W", 3011, 65),
                                       ("FILER.SYSTEM", "R", 3745, 65),
                                       ("CONVERT", "W", 3745, 69)]:
            events = traces[name]
            self.assertEqual(events[0], (62, op))
            self.assertEqual([rw for _, rw in events], [op] * 64)
            self.assertEqual(model["gaps"](events), [long, short] * 31 + [long])

    def test_zero_index_still_selects_switch_twice(self):
        trial = model["cases"]()["Indexed trial"]
        self.assertEqual(len(trial), 128)
        for (read, r), (write, w) in zip(trial[::2], trial[1::2]):
            self.assertEqual((r, w, write - read), ("R", "W", 1))
        self.assertEqual(trial[-1], (122105, "W"))

    def test_zero_flag_controls_retry(self):
        self.assertEqual(model["retry_target"](0), 0x4989)
        self.assertEqual(model["retry_target"](0xFA), 0x499E)


if __name__ == "__main__":
    unittest.main()
