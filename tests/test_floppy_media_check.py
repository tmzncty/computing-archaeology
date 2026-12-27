"""Check the driver result separately from the kernel's cache decision."""

from datetime import datetime
from itertools import product
from pathlib import Path
import runpy
import unittest


ROOT = Path(__file__).resolve().parents[1]
model = runpy.run_path(ROOT / "experiments" / "floppy-media-check" / "media_check.py")
Buffer, Media = model["Buffer"], model["Media"]
driver, kernel, serial = model["driver"], model["kernel"], model["copy_serial"]


class MediaCheckTests(unittest.TestCase):
    def test_month_and_second_contribute_to_the_same_byte(self):
        self.assertEqual([serial(t) for t in model["TIMES"]], [0x13E70201] * 2)
        self.assertEqual(serial(datetime(1989, 2, 1, 12, 34, 1, 990000)), 0x13E70364)

    def test_both_words_matter(self):
        for delta in (1, 0x10000, 0xFFFFFFFF):
            self.assertEqual(driver(0, delta, active=True), (Media.CHANGED, True))
        self.assertEqual(driver(0, 0, active=True), (Media.UNKNOWN, True))

    def test_quiet_line_after_switch(self):
        for ticks in (1, 36, 37):
            self.assertEqual(driver(0, 1, active=False, ticks=ticks), (Media.UNCHANGED, False))
            result = driver(0, 1, active=False, switched=True, ticks=ticks)
            self.assertEqual(result, (Media.UNKNOWN, False) if ticks <= 36 else (Media.CHANGED, True))
        with self.assertRaises(ValueError):
            driver(0, 1, active=False, switched=True, ticks=0)

    def test_dirty_buffer_on_another_unit_cannot_keep_this_one(self):
        for a, b in product((False, True), repeat=2):
            buffers = [Buffer("B", b), Buffer("A", False), Buffer("A", a)]
            self.assertEqual(kernel(Media.UNCHANGED, "A", buffers), "keep")
            self.assertEqual(kernel(Media.UNKNOWN, "A", buffers), "keep" if a else "rebuild")
            self.assertEqual(kernel(Media.CHANGED, "A", buffers),
                             "disk change error" if a else "rebuild")
        self.assertEqual(kernel(Media.UNKNOWN, "A", []), "rebuild")
