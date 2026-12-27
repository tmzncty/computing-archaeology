"""Boundary checks for the PC clock and MS-DOS removable-media model."""

from pathlib import Path
import runpy
import unittest


ROOT = Path(__file__).resolve().parents[1]
MODEL = runpy.run_path(ROOT / "experiments" / "pc-midnight" / "midnight.py")
BiosClock = MODEL["BiosClock"]
Dos = MODEL["Dos"]
DAY = MODEL["TICKS_PER_DAY"]


class MidnightTests(unittest.TestCase):
    def test_only_first_read_reports_midnight(self):
        clock = BiosClock()
        clock.advance(DAY - 1)
        self.assertEqual(clock.read(), (1573039, 0))
        clock.advance(1)
        self.assertEqual(clock.read(), (0, 1))
        self.assertEqual(clock.read(), (0, 0))

    def test_a_second_midnight_cannot_queue(self):
        clock = BiosClock()
        clock.advance(DAY)
        clock.advance(DAY + 3)
        self.assertEqual(clock.read(), (3, 1))
        with self.assertRaises(ValueError):
            clock.advance(-1)

    def test_reader_order(self):
        trial = MODEL["trial"]
        self.assertEqual(trial("clock"), (101, 0))
        self.assertEqual(trial("disk"), (101, 0))
        self.assertEqual(trial("discard"), (100, 0))

    def test_midnight_changes_media_decision_but_preserves_date(self):
        for last, elapsed, result in [(123, 1, "assume unchanged"),
                                      (DAY - 1, 1, "unknown"),
                                      (65535, 36, "assume unchanged"),
                                      (65535, 37, "unknown")]:
            with self.subTest(last=last, elapsed=elapsed):
                dos = Dos(BiosClock(last), 100)
                dos.clock.advance(elapsed)
                self.assertEqual(dos.media_check(last), result)
                self.assertEqual(dos.day, 100 + (last + elapsed >= DAY))
                self.assertEqual(dos.clock.read()[1], 0)

    def test_stalled_timer_fallback(self):
        dos = Dos(BiosClock(123), 100)
        self.assertEqual([dos.media_check(123) for _ in range(6)],
                         ["assume unchanged"] * 4 + ["unknown"] * 2)

    def test_last_hundredths(self):
        hundredths = MODEL["hundredths"]
        self.assertEqual([hundredths(n) for n in (0, 1, 2, 3)], [0, 5, 10, 16])
        self.assertEqual(hundredths(DAY - 1), 8639994)
