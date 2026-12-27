"""Boundary cases for the two 1981 IBM PC serial send paths."""

from pathlib import Path
import runpy
import unittest


ROOT = Path(__file__).resolve().parents[1]
MODEL = runpy.run_path(ROOT / "experiments" / "pc-serial-timeout" / "serial_timeout.py")
send = MODEL["send"]


class SerialTimeoutTests(unittest.TestCase):
    def test_early_timeout_can_look_like_success(self):
        april = send("April", 0x10, 0x60)
        october = send("October", 0x10, 0x60)
        self.assertEqual((april.ah, october.ah), (0x50, 0x80))
        self.assertFalse(april.timeout_bit)
        self.assertTrue(october.timeout_bit)
        for result in (april, october):
            self.assertEqual(result.stalled_at, "DSR")
            self.assertFalse(result.data_written)

    def test_order_and_irrelevant_modem_bits(self):
        for revision in ("April", "October"):
            for msr in range(256):
                for lsr in (0x00, 0x20, 0x40, 0x60):
                    result = send(revision, msr, lsr)
                    self.assertEqual(result.data_written,
                                     msr & 0x30 == 0x30 and bool(lsr & 0x20))
                    if result.data_written:
                        self.assertEqual(result.ah, 0)
                    elif msr & 0x20 == 0:
                        self.assertEqual(result.stalled_at, "DSR")
                    else:
                        self.assertEqual(result.stalled_at, "THRE" if msr & 0x10 else "CTS")
                        self.assertEqual(result.ah, 0x80)

    def test_unexamined_revision(self):
        with self.assertRaises(ValueError):
            send("1982", 0x30, 0x60)
