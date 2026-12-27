"""Replay two-drive observations and check the division of the chessboard."""

import csv
from dataclasses import dataclass
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
queens = runpy.run_path(HERE.parent / "1541-queens/queens.py")
# Host, unit 8, unit 9. Low bit is column A.
MASKS = (0x30, 0x43, 0x8c)
NORMAL = (b"\x28\x48", b"\x29\x49")
SHARED = (b"\x28\x48", b"\x28\x49")


def listeners(addresses, commands):
    """Only LISTEN bytes in one ATN interval, before the secondary address."""
    active = {8, 9}
    for byte in commands:
        if byte not in (0x28, 0x29):
            raise ValueError("only LISTEN 8 and LISTEN 9 are modeled")
        # On a mismatch this DOS waits for ATN release. A later byte cannot
        # bring the unit back into the current address sequence.
        active = {n for n in active if addresses[n - 8][0] == byte}
    return active


def partition(masks):
    if any(not 0 < mask < 256 for mask in masks) or any(
            sum(bool(mask & (1 << col)) for mask in masks) != 1 for col in range(8)):
        raise ValueError("give each starting column to exactly one processor")
    return tuple(sum(bool(board[0] & mask) for board in queens["reference"]())
                 for mask in masks)


@dataclass(frozen=True)
class Stop:
    event: str
    cycles: int
    counts: tuple
    addresses: tuple
    pending: int


def read_trials(path=HERE / "trials.csv"):
    trials = {i: [] for i in range(3)}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            trials[int(row["mode"])].append(Stop(
                row["event"], int(row["cycles"]),
                tuple(int(row[k]) for k in ("c64", "drive8", "drive9")),
                tuple(bytes.fromhex(row[k]) for k in ("address8", "address9")),
                int(row["pending8"])))
    return trials


def verify(mode, stops):
    expected = partition(MASKS)
    order = ["main", "ready", "launch", "after8"]
    if mode == 0:
        order.extend(["wait", "bits"])
    order.extend(["local", "hit", "hit", "hit", "join", "done", "success"])
    if [p.event for p in stops] != order or any(
            a.cycles >= b.cycles for a, b in zip(stops, stops[1:])):
        raise ValueError("incomplete or unordered trace")
    points = {p.event: p for p in stops}
    if points["done"].counts != expected or points["join"].counts[0] != expected[0]:
        raise ValueError("counts disagree with the first-row partition")
    for p in stops:
        shared = (mode == 2 and p.event in ("ready", "launch")) or (
            mode != 0 and p.event in ("after8", "local"))
        if p.addresses != (SHARED if shared else NORMAL):
            raise ValueError(f"unexpected address pair at {p.event}")
    hits = [p.counts for p in stops if p.event == "hit"]
    if mode == 0:
        start, end = points["wait"], points["bits"]
        if not (start.pending == 1 and end.pending == 0 and
                start.counts[1] < end.counts[1] == expected[1] and end.counts[2] == 0):
            raise ValueError("missing hold-off by unit 8")
    elif any(not 0 < a < b < c < limit for (a, b, c), limit in zip(zip(*hits), expected)):
        raise ValueError("missing evidence of three advancing searches")
    return points["done"].cycles - points["main"].cycles


if __name__ == "__main__":
    for addresses, commands in [(NORMAL, [0x28, 0x29]), (NORMAL, [0x28]), (SHARED, [0x28])]:
        print("LISTEN bytes", bytes(commands).hex(" "), "with addresses",
              *(p.hex() for p in addresses), "leaves", sorted(listeners(addresses, commands)))
    print("C64, drive 8, drive 9 solutions", partition(MASKS))
    for mode, stops in read_trials().items():
        elapsed = verify(mode, stops)
        print(f"Mode {mode} took {elapsed:,} C64 cycles")
        for p in stops:
            if p.event in ("wait", "bits", "hit"):
                print(f"  {p.event:4} {p.cycles:7,}   {p.counts}")
