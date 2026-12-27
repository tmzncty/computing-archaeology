# Can a floppy drive solve eight queens in one sector buffer?

[Article](../../docs/io/eight-queens-in-a-1541.md) · [Disk evidence and trace boundaries](../../docs/references/1541-queens-source-map.md)

This is a new program for the 6502 in a Commodore 1541. It has one 256-byte page for instructions, work and output. It keeps one queen per row and counts all solutions, including rotations and reflections as distinct arrangements.

## Explore the search

From the repository root, use Python 3.11 or later.

```bash
python experiments/1541-queens/queens.py
```

The standard-library model compares a row-mask search with an independent check of every column permutation. It prints the first solution, the number of solutions using each square and the corresponding trial counts for a square-by-square scan. The model and verifier retain extra records on the host for comparison. The drive routine only retains a single finished board.

## Execute the assembly without a ROM

Install the [cc65 tools](https://cc65.github.io/) with `ca65` and `ld65` on your path. Use a Python virtual environment for the emulator.

```bash
python -m pip install py65==1.2.0
python experiments/1541-queens/verify/trace.py
```

The verifier assembles [queens.s](queens.s) in a temporary directory, loads the resulting 140 bytes at `$0500` and calls them on a simulated 6502. It observes each of the 2,056 legal placements, verifies all 92 complete boards in order and checks all 73 output bytes. The remaining space holds 40 work bytes and three unused bytes.

In a temporary copy, change `adc #0` to `adc #1` at `hit`. All 92 boards still pass the permutation check. The output check fails because the shift already put a one into carry, so the modified program counts every visit twice.

## Add the command interpreter

Use local copies of just the first two [pinned inputs](../../docs/references/1541-directory-source-map.md#inputs), in order.

```bash
python experiments/1541-queens/verify/trace.py --rom \
  /path/to/dos1541-325302-01+901229-05.bin \
  /path/to/dos1541ii-251968-03.bin
```

This repeats the standalone check and runs five memory writes, two launches (`M-E` and `U3`) and two reads on each ROM. Expect identical replies, each followed by a carriage return. A final trial inserts the colon from the manual and stops before the resulting jump to `$003A`.

These runs use only local files and simulated memory. They assume a free buffer, initialized channel state and uninterrupted execution. They omit the C64, serial transfers, mechanical operations and hardware timing. They cannot establish how a live drive shares this buffer, how long the host can wait or whether anyone ran this puzzle on a contemporary drive.
