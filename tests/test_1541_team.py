"""Check the work split and the preserved C64 and drive observations."""

from dataclasses import replace
from pathlib import Path
import runpy
import unittest


team = runpy.run_path(Path(__file__).resolve().parents[1] / "experiments/1541-team/share.py")


class TeamTests(unittest.TestCase):
    def setUp(self):
        self.trials = team["read_trials"]()

    def test_search_partitions(self):
        work = team["work"]
        for mask, result in [(15, (1028, 46)), (31, (1299, 64)), (60, (1072, 68))]:
            self.assertEqual(work(mask), result)
            self.assertEqual(work(mask ^ 255), (2056 - result[0], 92 - result[1]))
        for empty in [0, 255]:
            with self.assertRaises(ValueError):
                work(empty)

    def test_observed_counts_and_cycles(self):
        self.assertEqual(set(self.trials), {15, 31, 60})
        for mask, events in self.trials.items():
            team["verify"](mask, events)
            self.assertEqual(events["launch"][0].cycles - events["upload"][0].cycles, 187571)
        self.assertEqual(team["elapsed"](self.trials[15]),
                         [(244556, 346063), (489786, 504263), (734503, 662886)])
        self.assertEqual(team["elapsed"](self.trials[60])[-1], (734503, 651844))

    def test_a_correct_sum_can_hide_a_wrong_split(self):
        events = self.trials[31]
        events["done"][1] = replace(events["done"][1], host=46, drive=46)
        with self.assertRaisesRegex(ValueError, "partition"):
            team["verify"](31, events)

    def test_final_counts_alone_do_not_show_overlap(self):
        events = self.trials[15]
        events["hit"] = [replace(p, drive=0) for p in events["hit"]]
        with self.assertRaisesRegex(ValueError, "overlapping"):
            team["verify"](15, events)

    def test_early_request(self):
        events = self.trials[31]
        wait, bits = events["wait"][0], events["bits"][0]
        self.assertEqual((wait.drive, bits.drive, bits.cycles - wait.cycles), (30, 64, 54014))
        events["wait"][0] = replace(wait, pending=0)
        with self.assertRaisesRegex(ValueError, "attention"):
            team["verify"](31, events)
