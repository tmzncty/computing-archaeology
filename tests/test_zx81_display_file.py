"""The ZX81's empty rows trade RAM for HALT cycles."""

from pathlib import Path
import runpy
import unittest

m = runpy.run_path(Path(__file__).resolve().parents[1] /
                   "experiments/zx81-display-file/display.py")
EMPTY, PADDED, Clear = m["EMPTY"], m["PADDED"], m["Clear"]
encode, clear, scan = m["encode"], m["clear"], m["scan"]


class DisplayTests(unittest.TestCase):
    def test_ramtop_boundary(self):
        self.assertEqual(clear(PADDED, 0x4CFF)[0], EMPTY)
        self.assertEqual(clear(EMPTY, 0x4D00)[0], PADDED)
        self.assertEqual(encode(EMPTY), b"\x76" * 25)
        self.assertEqual(encode(PADDED), b"\x76" + (bytes(32) + b"\x76") * 24)

    def test_invisible_space_can_extend_a_row(self):
        at = m["locate"](EMPTY, 0, 31)
        printed = m["write"](at, 0, 31, 0)
        self.assertEqual([len(encode(r)) for r in (EMPTY, at, printed)], [25, 56, 57])
        self.assertEqual(m["write"](printed, 0, 0, 0), printed)
        self.assertEqual(m["scroll"](printed), EMPTY)

    def test_two_lower_rows_survive_scrolling(self):
        rows = PADDED
        for count in range(24):
            self.assertEqual(len(encode(rows)), 793 - 32 * min(count, 22))
            rows = m["scroll"](rows)
        self.assertEqual(rows, EMPTY[:22] + PADDED[22:])

    def test_scan_totals_for_each_possible_row_width(self):
        for width in range(33):
            lines, chars, halts, idle, period = scan((bytes(width),) * 24)
            self.assertEqual((lines, chars, halts), (192, 192 * width, 192))
            self.assertEqual((idle, period), (192 * (33 - width), 207))

    def test_cost_of_rebuilding_padded_rows(self):
        self.assertEqual(clear(EMPTY, 0x8000)[1], Clear(768, 12672))
        self.assertEqual(clear(PADDED, 0x8000)[1], Clear(0, 0))
        short = EMPTY[:22] + PADDED[22:]
        self.assertEqual(clear(short, 0x8000)[1], Clear(704, 57376))
        self.assertEqual(clear(short, 0x8000, tail=5)[1], Clear(704, 58080))

    def test_character_and_instruction_boundary(self):
        self.assertEqual(m["write"](EMPTY, 0, 0, 0xA6)[0], b"\xa6")
        with self.assertRaises(ValueError):
            m["write"](EMPTY, 0, 0, 0x76)
        with self.assertRaises(ValueError):
            m["locate"](EMPTY, 22, 0)


if __name__ == "__main__":
    unittest.main()
