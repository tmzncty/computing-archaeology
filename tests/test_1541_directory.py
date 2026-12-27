"""Drive records, C64 line links and unsorted directory listings."""

from pathlib import Path
import runpy
import unittest

m = runpy.run_path(Path(__file__).resolve().parents[1] /
                   "experiments/1541-directory/directory.py")
directory, relink, lines, listing = (m[k] for k in ("directory", "relink", "lines", "listing"))


class DirectoryTests(unittest.TestCase):
    def test_drive_stream(self):
        stream = directory()
        self.assertEqual(len(stream), 544)
        self.assertEqual(stream[:6], bytes.fromhex("01 04 01 01 00 00"))
        self.assertEqual(stream[32:36], bytes.fromhex("01 01 0d 00"))
        self.assertEqual(stream[-32:-28], bytes.fromhex("01 01 2e 02"))
        self.assertTrue(stream.endswith(bytes(3)))
        self.assertEqual(sum(n for n, _ in m["DEMO"]) + 558, 664)

    def test_buffer_edges(self):
        for count, sizes in [(0, [64]), (6, [256]), (7, [256, 32]),
                             (14, [256, 256]), (15, [256, 256, 32])]:
            raw = directory(m["DEMO"][:count])
            self.assertEqual(list(map(len, m["pages"](raw))), sizes)

    def test_real_links_depend_on_placement(self):
        stream = directory()
        for base in (0x0801, 0x1001):
            ram = relink(stream, base)
            rows = list(lines(ram, base))
            self.assertEqual([r.address for r in rows[:3]], [base, base + 30, base + 62])
            self.assertEqual(rows[-1].address, base + 510)
            self.assertEqual(ram[-32:-30], m["word"](base + 540))
            self.assertEqual(len(rows), 17)

    def test_link_sentinel(self):
        raw = bytearray(directory())
        raw[32] = 0
        self.assertEqual(relink(raw), relink(directory()))
        raw[32:34] = b"\x01\x00"
        self.assertEqual(len(list(lines(relink(raw)))), 1)
        with self.assertRaises(ValueError):
            list(lines(directory()[2:]))

    def test_unsorted_list(self):
        ram = relink(directory())
        self.assertEqual(listing(ram, 4, 4), b"\r")
        self.assertEqual(listing(ram, 13, 13), listing(ram, 4, 13))
        for query, expected in [(13, [13, 5, 4, 1, 4, 11, 9, 4, 4, 6, 4]),
                                (14, [14, 9, 5, 13])]:
            text = listing(ram, query, query)
            self.assertTrue(text.endswith(b"\r"))
            self.assertEqual([int(row.split()[0]) for row in text.splitlines() if row], expected)

    def test_decimal_alignment_and_long_name(self):
        entries = [(9, "A"), (10, "B"), (99, "C"), (100, "D"), (300, "1234567890ABCDEF")]
        raw = directory(entries, 146)
        self.assertEqual(len(raw), 224)
        for row in listing(relink(raw)).splitlines()[2:-1]:
            self.assertEqual(row.index(b'"'), 5)
            self.assertEqual(row.index(b'PRG'), 24)


if __name__ == "__main__":
    unittest.main()
