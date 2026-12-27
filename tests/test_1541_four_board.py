"""Check the rectangular board geometry, job order and processor assignments."""

from itertools import combinations
from pathlib import Path
import runpy
import unittest


board = runpy.run_path(Path(__file__).resolve().parents[1] / "experiments/1541-four/board.py")
jobs = board["JOBS"]
solutions = board["solutions"]
totals = board["totals"]


class BoardTests(unittest.TestCase):
    def test_jobs_cover_each_pair_of_empty_rows_in_order(self):
        self.assertEqual([(a, b + 1) for a, b in jobs], list(combinations(range(10), 2)))

    def test_contiguous_and_separated_rows(self):
        # Empty rows at the two ends leave an ordinary eight by eight board.
        for job in [(0, 0), (0, 8), (8, 8)]:
            self.assertEqual(solutions(*job), 92)
        # Two empty rows in the middle give a count larger than a byte.
        self.assertEqual(solutions(4, 4), 308)
        self.assertEqual(solutions(1, 6), 114)

    def test_reflection_across_the_middle_of_the_board(self):
        for a, b in jobs:
            self.assertEqual(solutions(a, b), solutions(8 - b, 8 - a))

    def test_drive_order_and_host_share(self):
        for n, expected in enumerate([
                (7828,),
                (3806, 4022),
                (2728, 2468, 2632),
                (1954, 1888, 1852, 2134),
                (1776, 1662, 1586, 1258, 1546)]):
            self.assertEqual(totals(n), expected)
            self.assertEqual(sum(expected), 7828)

    def test_out_of_range_inputs(self):
        for invalid in [(-1, 0), (1, 0), (8, 9)]:
            with self.assertRaises(ValueError):
                solutions(*invalid)
        for n in [-1, 5]:
            with self.assertRaises(ValueError):
                totals(n)


class DriveTrials(unittest.TestCase):
    def test_timings_include_upload_and_readback(self):
        elapsed = [board["verify"](n, trace) for n, trace in enumerate(board["read_trials"]())]
        self.assertEqual(elapsed, [16349502, 8221703, 5727875, 4419432, 3737955])

    def test_correct_total_with_missing_progress(self):
        trial = board["read_trials"]()[4]
        trial[5]["unit10"] = trial[4]["unit10"]
        with self.assertRaisesRegex(ValueError, "overlap"):
            board["verify"](4, trial)

    def test_progress_with_wrong_assignment(self):
        trial = board["read_trials"]()[4]
        trial[4]["c64"] = "144"
        with self.assertRaisesRegex(ValueError, "job order"):
            board["verify"](4, trial)
