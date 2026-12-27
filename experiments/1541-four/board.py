"""Count eight nonattacking queens on eight columns and ten rows."""

import csv
from functools import cache
from itertools import combinations_with_replacement
from pathlib import Path


# Each number counts the occupied rows before one of the two empty rows.
JOBS = tuple(combinations_with_replacement(range(9), 2))


@cache
def solutions(a, b):
    """Count boards for one job using physical row and diagonal coordinates."""
    if not 0 <= a <= b <= 8:
        raise ValueError("expected 0 <= a <= b <= 8")
    rows = [r for r in range(10) if r != a and r != b + 1]
    columns, sums, differences = set(), set(), set()

    def place(i):
        if i == len(rows):
            return 1
        r = rows[i]
        count = 0
        for c in range(8):
            if c in columns or r + c in sums or r - c in differences:
                continue
            columns.add(c)
            sums.add(r + c)
            differences.add(r - c)
            count += place(i + 1)
            columns.remove(c)
            sums.remove(r + c)
            differences.remove(r - c)
        return count

    return place(0)


def totals(drives):
    """Return round-robin subtotals in device order starting at 8, then the C64."""
    if not 0 <= drives <= 4:
        raise ValueError("expected zero to four drives")
    counts = [0] * (drives + 1)
    for index, job in enumerate(JOBS):
        counts[index % len(counts)] += solutions(*job)
    return tuple(counts)


def read_trials(path=Path(__file__).with_name("trials.csv")):
    traces = [[] for _ in range(5)]
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            traces[int(row["drives"])].append(row)
    return traces


def verify(drives, trace):
    """Compare the saved observations with the coordinate solver."""
    events = ["main", "install", "launch", "local"]
    if drives == 4:
        events += ["job_end"] * 9
    events += ["join"] + ["added"] * drives + ["done", "success"]
    if [r["event"] for r in trace] != events:
        raise ValueError("unexpected checkpoint sequence")
    times = [int(r["cycles"]) for r in trace]
    if any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError("out-of-order timestamps")

    fields = [f"unit{8+i}" for i in range(drives)] + ["c64"]
    expected = totals(drives)
    previous = (0,) * len(fields)
    for row in trace[4:]:
        current = tuple(int(row[f]) for f in fields)
        if any(a > b or b > limit for a, b, limit in zip(previous, current, expected)):
            raise ValueError("invalid running count")
        if row["event"] in ("done", "success") and current != expected:
            raise ValueError("incorrect work split")
        previous = current
    if drives == 4:
        samples = [r for r in trace if r["event"] == "job_end"]
        # Every counter advanced across each of these sampled intervals.
        for field in fields:
            first = [int(r[field]) for r in samples[:7]]
            if any(a >= b for a, b in zip(first, first[1:])):
                raise ValueError("missing evidence of overlap")
        subtotal = 0
        for row, job in zip(samples, JOBS[4::5], strict=True):
            subtotal += solutions(*job)
            if int(row["c64"]) != subtotal:
                raise ValueError("unexpected host job order")
    return times[-2] - times[0]


if __name__ == "__main__":
    print(f"{len(JOBS)} choices of two empty rows on an 8 by 10 board")
    print("Drives     #8     #9    #10    #11    C64    Total       Cycles   Speedup")
    elapsed = [verify(n, trace) for n, trace in enumerate(read_trials())]
    for n, cycles in enumerate(elapsed):
        results = totals(n)
        devices = "".join(f"{count:7}" for count in results[:-1]).ljust(28)
        print(f"{n:6}{devices}{results[-1]:7}{sum(results):9}"
              f"{cycles:13,}{elapsed[0] / cycles:9.2f}x")
