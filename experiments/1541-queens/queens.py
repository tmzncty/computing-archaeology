"""Model a one-page 1541 search and its 73-byte reply."""

from itertools import permutations


def search():
    """Yield each legal prefix, one single-bit byte per occupied row."""
    def extend(board, cols, left, right):
        pending = 0xff ^ (cols | left | right)
        while pending:
            rest = pending & (pending - 1)
            bit = pending ^ rest
            pending = rest
            child = board + bytes([bit])
            yield child
            if len(child) < 8:
                yield from extend(child, cols | bit,
                                  ((left | bit) << 1) & 0xff, (right | bit) >> 1)

    yield from extend(b"", 0, 0, 0)


def square_tests(prefixes):
    """Cumulative square-by-square trials at each solution in this search order."""
    opened = 1  # the empty board also opens a row
    for prefix in prefixes:
        if len(prefix) < 8:
            opened += 1
        else:
            # All rows except the eight on the current path are exhausted.
            yield (opened - 8) * 8 + sum(bit.bit_length() for bit in prefix)


def reference():
    """Independent host check using column permutations and diagonal numbers."""
    for cols in permutations(range(8)):
        if (len({r + c for r, c in enumerate(cols)}) == 8 and
                len({r - c for r, c in enumerate(cols)}) == 8):
            yield bytes(1 << c for c in cols)


def report(boards):
    """Accumulate the output in a single pass, retaining only the first board."""
    result = bytearray(73)
    for board in boards:
        if result[0] == 0:
            result[1:9] = board
        result[0] += 1
        for row, bit in enumerate(board):
            result[9 + row * 8 + bit.bit_length() - 1] += 1
    return bytes(result)


def display(result):
    print(f"{result[0]} solutions, {len(result)} result bytes")
    print("   First solution          Visits per square")
    print("   A B C D E F G H          A  B  C  D  E  F  G  H")
    for row, bit in enumerate(result[1:9]):
        squares = " ".join("Q" if bit == 1 << col else "." for col in range(8))
        offset = 9 + row * 8
        counts = " ".join(f"{n:2}" for n in result[offset:offset + 8])
        print(f"{row + 1}  {squares}       {row + 1} {counts}")


if __name__ == "__main__":
    depths = [0] * 8
    boards = []
    for prefix in search():
        depths[len(prefix) - 1] += 1
        if len(prefix) == 8:
            boards.append(prefix)
    if boards != list(reference()):
        raise RuntimeError("mask search and permutation check disagree")
    print("Legal placements by depth", *depths)
    print("Equivalent single-square trials to first solution and to exhaustion",
          next(square_tests(search())), 8 * (1 + sum(depths[:-1])))
    display(report(boards))
