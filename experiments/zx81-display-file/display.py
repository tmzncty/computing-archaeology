"""ZX81 display space, scan timing and the work of expanding blank rows."""

from dataclasses import dataclass

ROWS, WIDTH = 24, 32
NEWLINE = b"\x76"
THRESHOLD = 0x4D00
# Each row is the stored prefix. A missing suffix represents spaces.
EMPTY = (b"",) * ROWS
PADDED = (bytes(WIDTH),) * ROWS


def encode(rows):
    return NEWLINE + b"".join(row + NEWLINE for row in rows)


def locate(rows, line, column):
    """PRINT AT reserves the columns preceding the next character."""
    if not (0 <= line < 22 and 0 <= column < WIDTH):
        raise ValueError("outside the 22-line PRINT area")
    return rows[:line] + (rows[line].ljust(column, b"\0"),) + rows[line + 1:]


def write(rows, line, column, code):
    if not 0 <= code <= 255 or code & 64:
        raise ValueError("expected a display character with bit 6 clear")
    rows = locate(rows, line, column)
    old = rows[line]
    new = old[:column] + bytes([code]) + old[column + 1:]
    return rows[:line] + (new,) + rows[line + 1:]


def scroll(rows):
    # DF_SZ = 2. Preserve the lower screen and append a short upper row.
    return rows[1:-2] + (b"",) + rows[-2:]


@dataclass(frozen=True)
class Clear:
    inserts: int
    copied: int


def clear(rows, top, tail=4):
    """Count ONE-SPACE calls and bytes shifted backward by LDDR only."""
    if top < THRESHOLD:
        return EMPTY, Clear(0, 0)
    inserts = copied = 0
    suffix = tail
    # CLS works forwards. At each insertion the rows below are still
    # untouched, so accumulate their original lengths in reverse.
    for row in reversed(rows):
        suffix += 1  # this row's terminator
        missing = WIDTH - len(row)
        inserts += missing
        copied += missing * suffix
        suffix += len(row)
    return PADDED, Clear(inserts, copied)


def slots():
    # LD R,A loads DD. EI and JP (HL) consume two fetches before the row.
    r = 0xDD + 2
    count = 1
    while r & 64:
        r = 0x80 | ((r + 1) & 0x7F)
        count += 1
    return count


def scan(rows):
    lines = ROWS * 8
    chars = 8 * sum(map(len, rows))
    halts = lines
    idle = lines * slots() - chars - halts
    # 4 T per M1, 13 for IM 1 entry, 58 through JP (HL).
    period = 4 * slots() + 13 + 58
    return lines, chars, halts, idle, period


def trials(top):
    rows, cost = clear(EMPTY, top)
    yield "First CLS", rows, cost
    rows, cost = clear(rows, top)
    yield "Repeat CLS", rows, cost
    rows = locate(rows, 0, 31)
    yield "AT 0,31", rows, None
    rows = write(rows, 0, 31, 0)
    yield "Print space", rows, None
    for i in range(1, 24):
        rows = scroll(rows)
        if i in (1, 22, 23):
            yield f"SCROLL x{i}", rows, None
    rows, cost = clear(rows, top)
    yield "Final CLS", rows, cost
    yield "Inverse A", write(rows, 0, 0, 0xA6), None


def main():
    for top in (0x4400, 0x8000):
        print(f"RAMTOP ${top:04X}")
        print("Stage          Bytes  Chars  HALTs  Idle  Line T  Inserts  LDDR bytes")
        for label, rows, cost in trials(top):
            _, chars, halts, idle, period = scan(rows)
            work = "" if cost is None else f"{cost.inserts:9} {cost.copied:11}"
            print(f"{label:14} {len(encode(rows)):5} {chars:6} {halts:6} {idle:5} {period:7}{work}")
        print()


if __name__ == "__main__":
    main()
