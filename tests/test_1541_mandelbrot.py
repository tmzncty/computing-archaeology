"""Check fixed-point escape arithmetic, five-worker packing and VIC-II layout."""

from hashlib import sha256
from pathlib import Path
import runpy
import unittest


m = runpy.run_path(Path(__file__).resolve().parents[1] / "experiments/1541-mandelbrot/mandel.py")
escape, shade = m["escape"], m["shade"]
line, worker, bitmap = m["line"], m["worker"], m["bitmap"]


class MandelbrotTests(unittest.TestCase):
    def test_radius_and_iteration_limit(self):
        self.assertEqual(escape(0, 0), 0)
        self.assertEqual(escape(-256, 0), 0)
        self.assertEqual(escape(512, 0), 1)
        self.assertEqual(escape(0, -512), 1)
        self.assertEqual(escape(384, 384), 1)
        self.assertEqual(escape(256, 0), 2)
        self.assertEqual(escape(-372, 3), 24)

    def test_signed_rounding_preserves_reflection(self):
        self.assertEqual(escape(-497, 3), 7)
        self.assertEqual(m["float_escape"](-497, 3), 5)
        for j in range(50):
            y = 3 + 6 * j
            for x in range(-552, 244, 5):
                self.assertEqual(escape(x, y), escape(x, -y))

    def test_thresholds_and_high_bit_first(self):
        self.assertEqual([shade(k) for k in (0, 1, 3, 4, 6, 7, 24)],
                         [0, 1, 1, 2, 2, 3, 3])
        self.assertEqual(line(0)[:6], bytes.fromhex("55 55 6f ff fc 0f"))
        self.assertEqual(line(49)[23:28], bytes.fromhex("6a aa aa aa a9"))

    def test_every_worker_supplies_ten_distinct_row_positions(self):
        rows = [None] * 50
        for w in range(5):
            data = worker(w)
            self.assertEqual(len(data), 400)
            for k in range(10):
                rows[w + 5 * k] = data[40 * k:40 * (k + 1)]
        self.assertEqual(rows, [line(j) for j in range(50)])

    def test_bitmap_cells(self):
        image = bitmap()
        self.assertEqual(len(image), 8000)
        # Walk the cells in memory order, then read the raster top to bottom.
        raster = [bytearray() for _ in range(200)]
        for offset in range(0, len(image), 8):
            top = (offset // 320) * 8
            for r, byte in enumerate(image[offset:offset + 8]):
                raster[top + r].append(byte)
        rows = [line(j) for j in range(50) for _ in range(2)]
        self.assertEqual(raster, rows[::-1] + rows)

    def test_bounds(self):
        for f, n in [(line, -1), (line, 50), (worker, -1), (worker, 5)]:
            with self.assertRaises(ValueError):
                f(n)

    def test_vice_bitmap_and_recorded_trials(self):
        self.assertEqual(sha256(bitmap()).hexdigest(),
                         "1fe59c17325f15c27f34e0f10fd43b1b84aab4fe77d6cc8b08a77ac2b47cc118")
        self.assertEqual(m["timings"](), {0: 85153311, 1: 23621173, 5: 22809430})
        self.assertEqual(m["differences"](), (539, 131))
