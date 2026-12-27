"""Selection, work partition and controls for the two-drive VICE run."""

from dataclasses import replace
from pathlib import Path
import runpy
import unittest


pair = runpy.run_path(Path(__file__).resolve().parents[1] / "experiments/1541-pair/bus.py")


class PairTests(unittest.TestCase):
    def test_selection(self):
        listeners = pair["listeners"]
        normal, shared = pair["NORMAL"], pair["SHARED"]
        self.assertEqual(listeners(normal, [0x28]), {8})
        self.assertEqual(listeners(normal, [0x29]), {9})
        self.assertEqual(listeners(normal, [0x28, 0x29]), set())
        self.assertEqual(listeners(shared, [0x28]), {8, 9})
        for address, original in zip(shared, normal):
            self.assertEqual(address[1], original[1])
            self.assertEqual(address[1] ^ 0x60, original[0])

    def test_partition(self):
        self.assertEqual(pair["partition"](pair["MASKS"]), (34, 20, 38))
        for masks in [(0x30, 0x43, 0x0c), (0x30, 0x43, 0x8d)]:
            with self.assertRaises(ValueError):
                pair["partition"](masks)

    def test_three_schedules(self):
        trials = pair["read_trials"]()
        self.assertEqual([pair["verify"](m, t) for m, t in trials.items()],
                         [652016, 573157, 368902])
        times = {p.event: p.cycles for p in trials[0]}
        self.assertEqual(times["bits"] - times["wait"], 86308)

    def test_correct_total_can_conceal_stalled_drive(self):
        trace = pair["read_trials"]()[2]
        for i, p in enumerate(trace):
            if p.event == "hit":
                trace[i] = replace(p, counts=(p.counts[0], 20, p.counts[2]))
        with self.assertRaisesRegex(ValueError, "advancing"):
            pair["verify"](2, trace)

    def test_detect_missing_restore(self):
        trace = pair["read_trials"]()[1]
        trace[-1] = replace(trace[-1], addresses=pair["SHARED"])
        with self.assertRaisesRegex(ValueError, "address"):
            pair["verify"](1, trace)
