"""Check channel chaining and one-page replay independently."""

import runpy
import unittest
from pathlib import Path


EXPERIMENTS = Path(__file__).resolve().parents[1] / "experiments"
trace = runpy.run_path(EXPERIMENTS / "channel-completion-boundaries" / "channel_completion.py")["trace"]
replay = runpy.run_path(EXPERIMENTS / "hasp-page-replay" / "page_replay.py")["replay"]


class ChannelCompletionTests(unittest.TestCase):
    def test_same_transfer_different_device_status(self):
        normal = trace(unit_check=False)
        fault = trace(unit_check=True)
        self.assertEqual(normal[:-2], fault[:-2])
        self.assertEqual(normal[-4].action, "channel end (CCW2 residual 0 bytes)")
        self.assertEqual(normal[-3].actor, "printer")
        self.assertEqual(normal[-2].action, "device end")
        self.assertEqual(fault[-2].action, "device end + unit check")
        self.assertIn("CCW3 starts WRITE B", normal[-1].action)
        self.assertIn("CCW3 withheld", fault[-1].action)
        self.assertFalse(any("WRITE B" in e.action for e in fault))

    def test_two_buffers_one_write_before_device_end(self):
        events = trace(unit_check=False)
        self.assertEqual(sum(e.actor == "CPU" for e in events), 1)
        self.assertEqual([e.action for e in events if "transferred" in e.action],
                         ["CCW1 transferred 48 bytes", "CCW2 transferred 84 bytes"])
        self.assertEqual([e.action for e in events[:-2] if "starts" in e.action],
                         ["CCW1 starts WRITE A"])


class PageReplayTests(unittest.TestCase):
    def test_article_examples(self):
        self.assertEqual(replay(10, 6, (4, 8)), range(9, 11))
        self.assertEqual(replay(10, 0, (4, 8)), range(1, 11))
        self.assertEqual(replay(10, 6, ()), range(7, 11))

    def test_before_and_after_automatic_skip(self):
        self.assertEqual(replay(6, 6, ()), range(1, 7))
        self.assertEqual(replay(7, 6, ()), range(7, 8))
        self.assertEqual(replay(7, 0, ()), range(1, 8))

    def test_last_program_skip_at_limit(self):
        self.assertEqual(replay(10, 6, (4,)), range(5, 11))
        with self.assertRaises(ValueError):
            replay(11, 6, (4,))

    def test_invalid_counts_and_out_of_range_skips(self):
        for args in [(0, 6, ()), (2, -1, ()), (2, 6, (0,)), (2, 6, (2,)), (2, 6, (3,))]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                replay(*args)
