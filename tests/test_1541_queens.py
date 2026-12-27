"""Cross-check the single-page search, historical comparison and reply layout."""

from pathlib import Path
import runpy
import unittest


model = runpy.run_path(Path(__file__).resolve().parents[1] /
                       "experiments/1541-queens/queens.py")


class QueensTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prefixes = list(model["search"]())
        cls.boards = [p for p in cls.prefixes if len(p) == 8]
        cls.reply = model["report"](cls.boards)

    def test_solutions_against_permutations(self):
        self.assertEqual(self.boards, list(model["reference"]()))
        self.assertEqual(len(set(self.boards)), 92)
        self.assertEqual(self.boards[0], bytes.fromhex("01 10 80 20 04 40 02 08"))

    def test_scan_costs(self):
        counts = [sum(len(p) == n for p in self.prefixes) for n in range(1, 9)]
        self.assertEqual(counts, [8, 42, 140, 344, 568, 550, 312, 92])
        self.assertEqual(8 * (1 + sum(counts[:-1])), 15720)
        totals = list(model["square_tests"](self.prefixes))
        gaps = [b - a for a, b in zip([0] + totals, totals)]
        self.assertEqual((gaps[0], min(gaps), max(gaps)), (876, 8, 876))

    def test_result_bytes(self):
        self.assertEqual(len(self.reply), 73)
        self.assertEqual(self.reply[:9], bytes([92]) + self.boards[0])
        visits = self.reply[9:]
        self.assertEqual(list(visits[:8]), [4, 8, 16, 18, 18, 16, 8, 4])
        for row in range(8):
            self.assertEqual(sum(visits[8 * row:8 * row + 8]), 92)
            self.assertEqual(sum(visits[row::8]), 92)
            for col in range(8):
                self.assertEqual(visits[8 * row + col],
                                 sum(p[row] == 1 << col for p in self.boards))

    def test_single_board_and_empty_search(self):
        self.assertEqual(model["report"]([]), bytes(73))
        single = model["report"](self.boards[:1])
        self.assertEqual(single[0], 1)
        self.assertEqual(sum(single[9:]), 8)
        self.assertEqual(single[9:17], bytes([1]) + bytes(7))
