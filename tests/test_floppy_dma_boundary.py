"""Check AT DMA end addresses and DOS floppy recovery for direct and staged reads."""

from pathlib import Path
import runpy
import unittest


model = runpy.run_path(Path(__file__).resolve().parents[1] /
                       "experiments" / "floppy-dma-boundary" / "dma_boundary.py")
dma_address, rejected, attempts = (model[k] for k in ("dma_address", "rejected", "attempts"))
scratch = model["SCRATCH"]


class FloppyDmaTests(unittest.TestCase):
    def test_last_byte_is_inclusive(self):
        self.assertFalse(rejected(0x1FE00, 512))
        self.assertTrue(rejected(0x1FE01, 512))
        self.assertFalse(rejected(0x10000, 65536))
        self.assertTrue(rejected(0x10001, 65536))
        self.assertFalse(rejected(0x1FFFF, 1))
        self.assertTrue(rejected(0x1FFFF, 2))

    def test_counter_does_not_carry_into_page(self):
        self.assertEqual(dma_address(0x1FE01, 510), 0x1FFFF)
        self.assertEqual(dma_address(0x1FE01, 511), 0x10000)
        self.assertEqual(dma_address(0x20000, 0), 0x20000)

    def test_one_side_of_track(self):
        self.assertEqual(attempts(0x1F600, 5), [(1, 5, 0x1F600)])
        self.assertEqual(attempts(0x1FF00, 1), [(1, 1, 0x1FF00), (1, 1, scratch)])
        self.assertEqual(attempts(0x1FF00, 5)[1:], [(1, 1, scratch), (2, 4, 0x20100)])

    def test_exact_split_still_uses_buffer(self):
        self.assertEqual(attempts(0x1FC00, 5)[1:],
                         [(1, 2, 0x1FC00), (3, 1, scratch), (4, 2, 0x20200)])
        self.assertEqual(attempts(0x1FC00, 3)[1:], [(1, 2, 0x1FC00), (3, 1, scratch)])

    def test_every_low_address_for_five_sectors(self):
        rejected_starts = 0
        aligned = []
        for start in range(0x10000, 0x20000):
            calls = attempts(start, 5)
            crosses = start + 5 * 512 > 0x20000
            self.assertEqual(rejected(start, 5 * 512), crosses)
            if crosses:
                rejected_starts += 1
                if start % 512 == 0:
                    aligned.append(start)
                calls = calls[1:]
            self.assertEqual(sum(c.address == scratch for c in calls), int(crosses))
            next_id = 1
            for sector, count, address in calls:
                self.assertEqual(sector, next_id)
                self.assertFalse(rejected(address, count * 512))
                if address == scratch:
                    self.assertEqual(count, 1)
                else:
                    self.assertEqual(address, start + (sector - 1) * 512)
                next_id += count
            self.assertEqual(next_id, 6)
        self.assertEqual(rejected_starts, 2559)
        self.assertEqual(aligned, [0x1F800, 0x1FA00, 0x1FC00, 0x1FE00])

    def test_out_of_scope(self):
        for length in (0, 65537):
            with self.assertRaises(ValueError):
                rejected(0, length)
        for count in (0, 19):
            with self.assertRaises(ValueError):
                attempts(0, count)
