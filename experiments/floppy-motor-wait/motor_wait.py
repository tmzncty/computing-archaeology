"""IBM PC and AT diskette waits. Units are instructions, requested time and ticks."""

from dataclasses import dataclass


def pc_loops(write: bool, running: bool, eighths: int = 4) -> int:
    """The PC loads CX with zero before a self-targeting LOOP."""
    return 65536 * eighths if write and not running else 0


def at84_units(write: bool, eighths: int) -> int:
    """January 1984 GET_PARM applies two different minimums."""
    return max(eighths, 8 if write else 5)


@dataclass(frozen=True)
class Wait:
    hook: bool = False
    requested_us: int = 0
    refresh_counts: int = 0


def at_wait(running: bool, eighths: int = 8, *, handled: bool = False,
            stopped_during_hook: bool = False, busy: bool = False) -> Wait:
    """In the June 1985 path a new motor gets a hook, then possibly a timed wait and fallback."""
    if running:
        return Wait()
    if handled and not stopped_during_hook:
        return Wait(hook=True)
    units = max(eighths, 8)
    return Wait(True, units * 125000, units * 8286 if busy else 0)


@dataclass
class Motors:
    """AT drive A/B motor bits and their shared eight-bit countdown."""
    mask: int = 0
    count: int = 0

    def start(self, drive: int) -> bool:
        """Return whether this motor was newly enabled."""
        bit = 1 << drive
        running = bool(self.mask & bit)
        self.mask |= bit
        self.count = 255
        return not running

    def finish(self, ticks: int = 37) -> None:
        self.count = ticks

    def tick(self) -> bool:
        """Return whether the BIOS issues an off command, even if already off."""
        self.count = (self.count - 1) & 255
        if self.count:
            return False
        self.mask = 0
        return True


def main():
    for write in (False, True):
        for running in (False, True):
            print(f"{'write' if write else 'read ':5} {'warm' if running else 'cold'}  "
                  f"PC LOOPs {pc_loops(write, running):6}  "
                  f"1985 AT timed request {at_wait(running).requested_us:7} us")
    for eighths in (4, 8, 10):
        wait = at_wait(False, eighths, busy=True)
        print(f"table {eighths:2} -> 1984 read/write units "
              f"{at84_units(False, eighths)}/{at84_units(True, eighths)}, "
              f"1985 request {wait.requested_us} us, if busy {wait.refresh_counts} counts")
    motors = Motors()
    motors.start(0)
    motors.finish()
    for tick in range(1, 330):
        if motors.tick():
            print(f"tick {tick}: off command, motor bits {motors.mask:02b}")
        if tick == 36:
            motors.start(1)
            motors.finish()
            print(f"tick {tick}: B finishes, motor bits {motors.mask:02b}, count {motors.count}")


if __name__ == "__main__":
    main()
