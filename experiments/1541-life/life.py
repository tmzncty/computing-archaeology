"""Coordinate model of Conway's Life on a 40 by 25 torus split into five strips."""

from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path


WIDTH, HEIGHT = 40, 25
STRIP = 5


def initial():
    """Place a southeast glider at the lower edge of each strip."""
    glider = ((1, 0), (2, 1), (0, 2), (1, 2), (2, 2))
    return {(2 + 8 * i + x, 2 + STRIP * i + y)
            for i in range(5) for x, y in glider}


def demo():
    """Start mirrored diamond outlines on either side of the board's center."""
    cells = set()
    for y in range(HEIGHT):
        dy = abs(y - 12)
        for x in range(WIDTH):
            dx = min(abs(x - 19), abs(x - 20))
            if abs(dx - 5) + dy == 7 or dx + abs(dy - 5) == 7:
                cells.add((x, y))
    return cells


def step(board, isolated=False):
    """Advance all cells together. Isolated strips treat adjacent strips as dead."""
    neighbors = Counter()
    for x, y in board:
        for dy in (-1, 0, 1):
            row = (y + dy) % HEIGHT
            if isolated and row // STRIP != y // STRIP:
                continue
            for dx in (-1, 0, 1):
                if dx or dy:
                    neighbors[(x + dx) % WIDTH, row] += 1
    return {cell for cell, n in neighbors.items()
            if n == 3 or (n == 2 and cell in board)}


def pack(board):
    """Store five bytes per row, leftmost cell in bit seven."""
    data = bytearray(HEIGHT * (WIDTH // 8))
    for x, y in board:
        if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
            raise ValueError("cell outside the board")
        data[y * (WIDTH // 8) + x // 8] |= 0x80 >> (x % 8)
    return bytes(data)


def timings():
    """Validate the captured cycle totals and final boards without VICE."""
    with Path(__file__).with_name("trials.csv").open(newline="") as file:
        rows = list(csv.DictReader(file))
    phases = ("setup", "dispatch", "local", "collect", "display", "cleanup")
    result = {}
    for r in rows:
        key = (r["seed"], r["mode"])
        board = {"gliders": initial, "diamonds": demo}[r["seed"]]()
        for _ in range(int(r["steps"])):
            board = step(board, isolated=r["mode"] == "cut")
        if sha256(pack(board)).hexdigest() != r["packed_sha256"]:
            raise ValueError(f"wrong final board for {key}")
        total = sum(int(r[field]) for field in phases)
        if int(r["total"]) != total or key in result:
            raise ValueError(f"invalid trace for {key}")
        result[key] = total
    return result


if __name__ == "__main__":
    shared = isolated = initial()
    print("Generation    Shared live    Isolated live    Different cells")
    for t in range(21):
        if t <= 4 or t == 20:
            print(f"{t:10}    {len(shared):11}    {len(isolated):13}    "
                  f"{len(shared ^ isolated):15}")
        shared = step(shared)
        isolated = step(isolated, isolated=True)
    print(f"Packed board {len(pack(initial()))} bytes")
    for (seed, mode), cycles in timings().items():
        print(f"{seed:9} {mode:5} {cycles:10,} cycles")
