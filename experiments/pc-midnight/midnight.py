"""Who sees the IBM PC midnight flag? All times are simulated."""

from dataclasses import dataclass


TICKS_PER_DAY = 0x1800B0


@dataclass
class BiosClock:
    ticks: int = 0
    pending: bool = False

    def advance(self, count: int) -> None:
        if count < 0:
            raise ValueError("cannot run time backwards")
        wraps, self.ticks = divmod(self.ticks + count, TICKS_PER_DAY)
        self.pending = self.pending or wraps > 0

    def read(self) -> tuple[int, int]:
        flag = int(self.pending)
        self.pending = False
        return self.ticks, flag


def hundredths(ticks: int) -> int:
    """Integer conversion in the MS-DOS 4.0 TIM$READ routine."""
    return ticks * 5 * 65536 // 59659


@dataclass
class Dos:
    clock: BiosClock
    day: int
    stalled_checks: int = 0

    def read_clock(self) -> tuple[int, int]:
        ticks, flag = self.clock.read()
        if flag:
            self.day += 1
        return self.day, hundredths(ticks)

    def media_check(self, last_access: int) -> str:
        """Same removable drive, no change line. Last access stays fixed."""
        now, flag = self.clock.read()
        self.day += flag & 1
        elapsed = (now - last_access) & 0xFFFFFFFF
        if elapsed == 0:
            if self.stalled_checks >= 4:
                return "unknown"
            self.stalled_checks += 1
        return "assume unchanged" if elapsed <= 36 else "unknown"


def trial(first: str) -> tuple[int, int]:
    clock = BiosClock(TICKS_PER_DAY - 1)
    dos = Dos(clock, day=100)
    clock.advance(1)
    if first == "disk":
        dos.media_check(TICKS_PER_DAY - 1)
    elif first == "discard":
        clock.read()
    elif first != "clock":
        raise ValueError("expected clock, disk or discard")
    return dos.read_clock()


if __name__ == "__main__":
    print(f"Last tick of the day: {TICKS_PER_DAY - 1} = "
          f"{hundredths(TICKS_PER_DAY - 1)} hundredths since midnight")
    for reader in ("clock", "disk", "discard"):
        day, time = trial(reader)
        print(f"first={reader:7}  day={day}  hundredths={time}")
    print("One tick after the previous access:")
    for previous in (1000, TICKS_PER_DAY - 1):
        clock = BiosClock(previous)
        clock.advance(1)
        dos = Dos(clock, day=100)
        print(f"{previous} -> {clock.ticks}  {dos.media_check(previous)}")
