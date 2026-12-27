"""Independent arithmetic and bitmap model for a five-processor Mandelbrot image."""

import csv
from functools import cache
from hashlib import sha256
from pathlib import Path


LIMIT = 24


def escape(x0, y0):
    """Return the first escaping iteration, or zero at the limit. Units are 1/256."""
    x, y = x0, y0
    for k in range(1, LIMIT + 1):
        if abs(x) >= 512 or abs(y) >= 512:
            return k
        xx, yy = x * x // 256, y * y // 256
        if xx + yy >= 1024:
            return k
        # Truncate the signed product toward zero before doubling it.
        product = x * y
        xy = abs(product) // 256
        if product < 0:
            xy = -xy
        x, y = xx - yy + x0, 2 * xy + y0
    return 0


def float_escape(x0, y0):
    """Use the same sample point and iteration limit with floating-point arithmetic."""
    x = a = x0 / 256
    y = b = y0 / 256
    for k in range(1, LIMIT + 1):
        if x * x + y * y >= 4:
            return k
        x, y = x * x - y * y + a, 2 * x * y + b
    return 0


def shade(k):
    """Map the escape time to a two-bit VIC-II color index."""
    if not k:
        return 0
    if k <= 3:
        return 1
    return 2 if k <= 6 else 3


@cache
def line(j):
    """Pack a half-image row from left to right, starting with the high bit pair."""
    if not 0 <= j < 50:
        raise ValueError("row must be in 0..49")
    row = bytearray(40)
    for i in range(160):
        color = shade(escape(-552 + 5 * i, 3 + 6 * j))
        row[i // 4] |= color << (6 - 2 * (i % 4))
    return bytes(row)


def worker(w):
    """Return ten consecutive output records for processor w."""
    if not 0 <= w < 5:
        raise ValueError("worker must be in 0..4")
    return b"".join(line(j) for j in range(w, 50, 5))


def bitmap():
    """Mirror and double the rows, then place bytes in VIC-II cell order."""
    image = bytearray(8000)
    for j in range(50):
        for r in (98 - 2 * j, 99 - 2 * j, 100 + 2 * j, 101 + 2 * j):
            # Each cell holds eight successive raster lines.
            offset = (r // 8) * 320 + r % 8
            image[offset:offset + 320:8] = line(j)
    return bytes(image)


def differences():
    """Count changed escape times and changed color indices in the computed half."""
    times = colors = 0
    for j in range(50):
        for i in range(160):
            point = -552 + 5 * i, 3 + 6 * j
            fixed = escape(*point)
            floating = float_escape(*point)
            times += fixed != floating
            colors += shade(fixed) != shade(floating)
    return times, colors


def timings():
    """Check the captured overlap, then report cycles through completion of the picture."""
    traces = {0: [], 1: [], 5: []}
    with Path(__file__).with_name("trials.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            traces[int(row["rows_per_read"])].append(row)
    elapsed = {}
    for batch, trace in traces.items():
        middle = (["launch", "local"] + ["sample"] * 10 + ["join"] + ["fetched"] * 4
                  if batch else ["local"] * 5)
        if [r["event"] for r in trace] != ["main", *middle, "done", "ready"]:
            raise ValueError("incomplete trace")
        times = [int(r["cycles"]) for r in trace]
        if any(a >= b for a, b in zip(times, times[1:])):
            raise ValueError("out-of-order measurements")
        if batch:
            for field in ("c64", "unit8", "unit9", "unit10", "unit11"):
                counts = [int(r[field]) for r in trace if r["event"] == "sample"]
                if (not 0 < counts[0] < counts[3] <= counts[-1] <= 10 or
                        counts != sorted(counts) or trace[-2][field] != "10"):
                    raise ValueError(f"inconsistent progress on {field}")
        elapsed[batch] = times[-2] - times[0]
    return elapsed


if __name__ == "__main__":
    for w in range(5):
        print(f"Worker {w}  {len(worker(w))} bytes  SHA-256 {sha256(worker(w)).hexdigest()}")
    image = bitmap()
    print(f"VIC-II bitmap  {len(image)} bytes  SHA-256 {sha256(image).hexdigest()}")
    times, colors = differences()
    print(f"Of 8,000 computed samples, {times} escape times and {colors} color indices "
          "differ from the floating-point reference.")
    cycles = timings()
    for batch, label in [(0, "Solo"), (1, "One row per read"), (5, "Five rows per read")]:
        print(f"{label:18} {cycles[batch]:10,} cycles  {cycles[0]/cycles[batch]:.2f}x")
