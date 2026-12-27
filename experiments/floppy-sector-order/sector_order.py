"""Separate sector translation, driver requests and order under the head."""

from math import gcd


def translation(sectors: int, step: int) -> list[int]:
    """DISKDEF with first sector 1 and a nonzero skew smaller than the track."""
    if not 0 < step < sectors:
        raise ValueError("expected a positive step smaller than the track")
    cycles = gcd(sectors, step)
    return [1 + (base + i * step) % sectors
            for base in range(cycles) for i in range(sectors // cycles)]


def track_io(table: list[int], first: int, count: int, good: bool) -> list[tuple[int, int]]:
    """TRACKIO requests as (starting ID, count) for a valid single-side read."""
    if first < 0 or count < 1 or first + count > len(table):
        raise ValueError("request outside the table")
    if good:
        return [(table[first], count)]
    return [(sector, 1) for sector in table[first:first + count]]


def elapsed(ring: list[int], calls: list[tuple[int, int]], missed: int) -> int:
    """Count equal slots from the first requested header to the last data end.

    Each call increments the ID internally. Only a new call incurs host delay.
    """
    position = {sector: i for i, sector in enumerate(ring)}
    if not ring or len(position) != len(ring) or missed < 0:
        raise ValueError("expected a nonempty ring of distinct IDs and nonnegative delay")
    if not calls:
        return 0
    if calls[0][0] not in position:
        raise ValueError("missing starting ID")
    start = position[calls[0][0]]
    now = start
    for index, (first, count) in enumerate(calls):
        if count <= 0:
            raise ValueError("positive sector count required")
        if index:
            now += missed
        for sector in range(first, first + count):
            if sector not in position:
                raise ValueError("missing sector ID")
            now += (position[sector] - now) % len(ring)
            now += 1
    return now - start


def main():
    ring = list(range(1, 27))
    skew = translation(26, 6)
    print("CP/M translation:", *skew)
    print("Missed starts between calls | direct slots | skew-six slots")
    for missed in (0, 1, 5, 6):
        direct = elapsed(ring, [(s, 1) for s in ring], missed)
        translated = elapsed(ring, [(s, 1) for s in skew], missed)
        print(f"{missed:27} | {direct:12} | {translated:14}")

    ids = list(range(1, 10))
    interleaved = [1, 6, 2, 7, 3, 8, 4, 9, 5]
    print("DOS table index 0, count 9, one missed start between calls")
    for good in (False, True):
        calls = track_io(ids, 0, 9, good)
        print(f"{len(calls)} call(s), first (ID, count) {calls[0]}, "
              f"ordered {elapsed(ids, calls, 1)} slots, "
              f"interleaved {elapsed(interleaved, calls, 1)} slots")


if __name__ == "__main__":
    main()
