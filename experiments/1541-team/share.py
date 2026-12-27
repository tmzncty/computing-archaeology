"""Compare search partitions and elapsed C64 cycles from the VICE runs."""

import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
queens = runpy.run_path(HERE.parent / "1541-queens/queens.py")


@dataclass(frozen=True)
class Stop:
    cycles: int
    host: int
    drive: int
    pending: int


def read_trials(path=HERE / "trials.csv"):
    trials = defaultdict(lambda: defaultdict(list))
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            point = Stop(*(int(row[k]) for k in ("cycles", "c64", "drive", "pending")))
            trials[int(row["mask"], 16)][row["event"]].append(point)
    return trials


def work(mask):
    """Count legal placements, including partial boards, and complete solutions."""
    if not 0 < mask < 255:
        raise ValueError("each processor needs at least one starting column")
    placements = solutions = 0
    for prefix in queens["search"]():
        if prefix[0] & mask:
            placements += 1
            solutions += len(prefix) == 8
    return placements, solutions


def elapsed(events):
    """Compare like batch sizes, starting the shared clock before upload."""
    solo = events["solo_start"][0].cycles
    team = events["upload"][0].cycles
    return [(a.cycles - solo, b.cycles - team)
            for a, b in zip(events["solo_end"], events["done"], strict=True)]


def verify(mask, events):
    boards = list(queens["reference"]())
    drive = sum(bool(b[0] & mask) for b in boards)
    host = len(boards) - drive
    if len(elapsed(events)) != 3 or any(
            p.host != len(boards) for p in events["solo_end"]):
        raise ValueError("incomplete solo comparison")
    for launch, local, join, done in zip(
            events["launch"], events["local"], events["join"], events["done"], strict=True):
        if not launch.cycles < local.cycles < join.cycles < done.cycles:
            raise ValueError("out-of-order events")
        if join.host != host or (done.host, done.drive) != (host, drive):
            raise ValueError("partial counts disagree with the partition")
    if mask == 0x0f:
        points = events["hit"]
        if len(points) != 3 or not all(
                events["local"][0].cycles < a.cycles < b.cycles < events["join"][0].cycles
                and 0 < a.host < b.host < host and 0 < a.drive < b.drive < drive
                for a, b in zip(points, points[1:])):
            raise ValueError("missing evidence of overlapping searches")
    if mask == 0x1f:
        wait, bits = events["wait"][0], events["bits"][0]
        if not (events["join"][0].cycles < wait.cycles < bits.cycles < events["done"][0].cycles
                and wait.pending == 1 and bits.pending == 0 and wait.drive < bits.drive == drive):
            raise ValueError("missing delayed attention response")


if __name__ == "__main__":
    for mask, events in read_trials().items():
        verify(mask, events)
        columns = "".join(c for i, c in enumerate("ABCDEFGH") if mask & (1 << i))
        print(f"\nDrive starts in {columns}")
        for label, part in [("C64", mask ^ 255), ("1541", mask)]:
            placements, solutions = work(part)
            print(f"{label:4}  {placements:4} placements  {solutions:2} solutions")
        print("Runs    Solo cycles    Shared cycles    Saved")
        for n, (solo, team) in enumerate(elapsed(events), 1):
            print(f"{n:4}    {solo:11,}    {team:13,}    {solo - team:+8,}")
