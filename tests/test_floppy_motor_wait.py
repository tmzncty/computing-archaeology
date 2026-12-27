"""The table default hides the change in the AT read minimum."""

from pathlib import Path
import runpy
import unittest


model = runpy.run_path(Path(__file__).resolve().parents[1] /
                       "experiments" / "floppy-motor-wait" / "motor_wait.py")
pc_loops, at84_units, at_wait = (model[k] for k in ("pc_loops", "at84_units", "at_wait"))
Wait, Motors = model["Wait"], model["Motors"]


class MotorTests(unittest.TestCase):
    def test_pc_only_waits_on_newly_enabled_write(self):
        self.assertEqual([pc_loops(w, r) for r in (False, True) for w in (False, True)],
                         [0, 262144, 0, 0])
        self.assertEqual(pc_loops(True, False, 0), 0)

    def test_floors_on_both_sides_of_threshold(self):
        for value in range(256):
            self.assertEqual(at84_units(False, value), max(5, value))
            self.assertEqual(at84_units(True, value), max(8, value))
            self.assertEqual(at_wait(False, value).requested_us, max(8, value) * 125000)
        self.assertEqual(at_wait(True), Wait())

    def test_hook_and_refresh_fallback(self):
        self.assertEqual(at_wait(False, handled=True), Wait(True))
        self.assertEqual(at_wait(False, handled=True, stopped_during_hook=True),
                         Wait(True, 1000000))
        self.assertEqual(at_wait(False, busy=True), Wait(True, 1000000, 66288))
        self.assertEqual(at_wait(False, 10, busy=True), Wait(True, 1250000, 82860))

    def test_access_before_timeout_extends_both_motors(self):
        motors = Motors()
        self.assertTrue(motors.start(0))
        self.assertEqual(motors.count, 255)
        motors.finish()
        for _ in range(36):
            self.assertFalse(motors.tick())
        self.assertEqual(motors.count, 1)
        self.assertTrue(motors.start(1))
        self.assertEqual(motors.mask, 3)
        self.assertFalse(motors.start(0))
        motors.finish()
        self.assertEqual([i for i in range(1, 38) if motors.tick()], [37])
        self.assertEqual(motors.mask, 0)
        self.assertTrue(motors.start(0))

    def test_counter_does_not_saturate_at_zero(self):
        motors = Motors()
        motors.start(0)
        motors.finish()
        self.assertEqual([i for i in range(1, 294) if motors.tick()], [37, 293])
        self.assertEqual(motors.mask, 0)
        self.assertFalse(motors.tick())
        self.assertEqual(motors.count, 255)
