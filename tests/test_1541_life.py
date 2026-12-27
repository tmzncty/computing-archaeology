"""Check the strip boundaries, moving gliders and packed 40 by 25 board."""

from pathlib import Path
import re
import runpy
import unittest


life = runpy.run_path(Path(__file__).resolve().parents[1] / "experiments/1541-life/life.py")
initial, step, pack, demo = (life[k] for k in ("initial", "step", "pack", "demo"))


class LifeTests(unittest.TestCase):
    def test_horizontal_wrap_in_both_modes(self):
        horizontal = {(39, 2), (0, 2), (1, 2)}
        vertical = {(0, 1), (0, 2), (0, 3)}
        for isolated in (False, True):
            self.assertEqual(step(horizontal, isolated), vertical)
            self.assertEqual(step(vertical, isolated), horizontal)

    def test_vertical_wrap_and_strip_edges(self):
        # A blinker straddling any boundary collapses without exchange.
        for y in range(0, 25, 5):
            vertical = {(20, (y - 1) % 25), (20, y), (20, y + 1)}
            horizontal = {(19, y), (20, y), (21, y)}
            self.assertEqual(step(vertical), horizontal)
            self.assertEqual(step(vertical, isolated=True), set())

    def test_first_missing_birth_at_each_boundary(self):
        board = initial()
        shared = step(board)
        cut = step(board, isolated=True)
        self.assertEqual(len(board), 25)
        self.assertEqual(len(shared), 25)
        self.assertEqual(len(cut), 20)
        self.assertEqual(shared - cut, {(3 + 8 * i, (5 * i + 5) % 25) for i in range(5)})

    def test_isolated_gliders_become_stationary_blocks(self):
        board = initial()
        for n in (20, 15, 20):
            board = step(board, isolated=True)
            self.assertEqual(len(board), n)
        expected = {(8 * i + x, 5 * i + y)
                    for i in range(5) for x in (3, 4) for y in (3, 4)}
        self.assertEqual(board, expected)
        self.assertEqual(step(board, isolated=True), expected)

    def test_gliders_advance_one_cell_every_four_generations(self):
        start = initial()
        board = start.copy()
        for distance in range(1, 41):
            for _ in range(4):
                board = step(board)
            self.assertEqual(board, {((x + distance) % 40, (y + distance) % 25)
                                     for x, y in start})

    def test_packing_and_bounds(self):
        data = pack({(0, 0), (7, 0), (8, 0), (0, 1), (39, 24)})
        self.assertEqual(data, bytes.fromhex("81 80 00 00 00 80") + bytes(118) + b"\x01")
        for cell in [(-1, 0), (0, -1), (40, 0), (0, 25)]:
            with self.assertRaises(ValueError):
                pack({cell})

    def test_demo_keeps_crossing_boundaries(self):
        board = demo()
        seen = {pack(board)}
        for _ in range(80):
            following = step(board)
            self.assertNotEqual(following, step(board, isolated=True))
            seen.add(pack(following))
            board = following
        self.assertEqual(len(seen), 81)

    def test_assembly_seeds(self):
        source = Path(life["__file__"]).with_name("seeds.inc").read_text()
        seeds = bytes(int(n, 16) for n in re.findall(r"\$([0-9a-f]{2})", source))
        self.assertEqual(seeds, pack(demo()) + pack(initial()))

    def test_traces_have_the_expected_boards_and_cycles(self):
        self.assertEqual(life["timings"](), {
            ("diamonds", "solo"): 12440441,
            ("diamonds", "full"): 37679492,
            ("diamonds", "edges"): 27941716,
            ("gliders", "edges"): 10902151,
            ("gliders", "cut"): 10888688,
        })
