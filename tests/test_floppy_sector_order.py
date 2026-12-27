"""Regression checks for request order versus physical rotation."""

from pathlib import Path
import runpy
import unittest


model = runpy.run_path(Path(__file__).resolve().parents[1] /
                       "experiments" / "floppy-sector-order" / "sector_order.py")
translation, track_io, elapsed = (model[name] for name in ("translation", "track_io", "elapsed"))


class SectorOrderTests(unittest.TestCase):
    def test_diskdef_table_on_page_32(self):
        self.assertEqual(translation(26, 6), [
            1, 7, 13, 19, 25, 5, 11, 17, 23, 3, 9, 15, 21,
            2, 8, 14, 20, 26, 6, 12, 18, 24, 4, 10, 16, 22,
        ])

    def test_restart_after_each_cycle(self):
        for n in range(2, 28):
            for step in range(1, n):
                self.assertEqual(sorted(translation(n, step)), list(range(1, n + 1)))

    def test_first_is_an_index_and_good_uses_only_the_starting_id(self):
        table = [4, 1, 3, 2]
        self.assertEqual(track_io(table, 0, 1, False), [(4, 1)])
        self.assertEqual(track_io(table, 1, 2, False), [(1, 1), (3, 1)])
        # Deliberately false promise of consecutive IDs.
        self.assertEqual(track_io(table, 1, 2, True), [(1, 2)])

    def test_cpm_transition_between_cycles_has_one_more_slot(self):
        ring = list(range(1, 27))
        calls = [(i, 1) for i in translation(26, 6)]
        self.assertEqual(elapsed(ring, calls, 5), 152)
        self.assertEqual(elapsed(ring, calls, 6), 152 + 24 * 26)
        self.assertEqual(elapsed(ring, calls, 7), 152 + 25 * 26)
        self.assertEqual(elapsed(ring, [(i, 1) for i in ring], 1), 676)

    def test_interleave_reverses_the_ranking(self):
        ring = list(range(1, 10))
        alternate = [1, 6, 2, 7, 3, 8, 4, 9, 5]
        for good, ordered, spaced in [(False, 81, 17), (True, 9, 17)]:
            calls = track_io(ring, 0, 9, good)
            self.assertEqual(elapsed(ring, calls, 1), ordered)
            self.assertEqual(elapsed(alternate, calls, 1), spaced)
            self.assertEqual(elapsed(alternate[3:] + alternate[:3], calls, 1), spaced)

    def test_reject_out_of_scope_requests(self):
        with self.assertRaises(ValueError):
            track_io([1, 2], -1, 1, False)
        with self.assertRaises(ValueError):
            track_io([1, 2], 1, 2, True)
        with self.assertRaises(ValueError):
            elapsed([1, 1], [(1, 1)], 0)
        with self.assertRaises(ValueError):
            elapsed([1, 2], [(2, 2)], 0)
        with self.assertRaises(ValueError):
            translation(26, 0)
