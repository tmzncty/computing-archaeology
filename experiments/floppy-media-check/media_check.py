"""A successful MS-DOS 4.00 floppy media check with a 29h boot signature."""

from dataclasses import dataclass
from datetime import datetime
from enum import IntEnum


class Media(IntEnum):
    CHANGED = -1
    UNKNOWN = 0
    UNCHANGED = 1


@dataclass(frozen=True)
class Buffer:
    unit: str
    dirty: bool


def copy_serial(t: datetime) -> int:
    """DISKCOPY adds the two CX values and the two DX values independently."""
    high = t.year + (t.hour << 8 | t.minute)
    low = (t.month << 8 | t.day) + (t.second << 8 | t.microsecond // 10000)
    return (high & 0xFFFF) << 16 | (low & 0xFFFF)


def driver(saved: int, current: int, *, active: bool, switched: bool = False,
           ticks: int = 1) -> tuple[Media, bool]:
    """Return SI and whether the serial was compared. No saved change flag."""
    if not active:
        if not switched:
            return Media.UNCHANGED, False
        # LOSECHNG reuses the timer but discards its positive answer.
        if ticks <= 0:
            raise ValueError("this control needs a positive same-day interval")
        if ticks <= 36:
            return Media.UNKNOWN, False
    return (Media.UNKNOWN if current == saved else Media.CHANGED), True


def kernel(status: Media, unit: str, buffers: list[Buffer]) -> str:
    """Ordinary subsequent access, with no volume-label override."""
    if status == Media.UNCHANGED:
        return "keep"
    if any(b.unit == unit and b.dirty for b in buffers):
        return "keep" if status == Media.UNKNOWN else "disk change error"
    return "rebuild"


# Synthetic register inputs, to hundredths of a second.
TIMES = (datetime(1989, 1, 1, 12, 34, 1), datetime(1989, 2, 1, 12, 34, 0))


def main():
    for t in TIMES:
        print(f"{t}  DISKCOPY serial {copy_serial(t):08X}")
    saved, match = map(copy_serial, TIMES)
    other = copy_serial(TIMES[1].replace(second=1))
    clean = [Buffer("A", False)]
    dirty = [Buffer("A", True)]
    cases = [
        ("match, A clean", match, True, False, 1, clean),
        ("match, A dirty", match, True, False, 1, dirty),
        ("match, only B dirty", match, True, False, 1, clean + [Buffer("B", True)]),
        ("different, A clean", other, True, False, 1, clean),
        ("different, A dirty", other, True, False, 1, dirty),
        ("quiet, same drive", other, False, False, 37, dirty),
        ("quiet, switch, 36 ticks", other, False, True, 36, dirty),
        ("quiet, switch, 37 ticks", other, False, True, 37, dirty),
    ]
    print(f"{'Check on A':27} {'Compared':10} {'Driver':12} Kernel")
    for label, current, active, switched, ticks, buffers in cases:
        status, read = driver(saved, current, active=active, switched=switched, ticks=ticks)
        serial = f"{current:08X}" if read else "-"
        print(f"{label:27} {serial:10} {status.name:12} {kernel(status, 'A', buffers)}")


if __name__ == "__main__":
    main()
