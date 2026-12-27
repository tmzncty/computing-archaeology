# What did a blank line save on the ZX81?

[Article](../../docs/interaction/what-did-a-blank-line-save-on-the-zx81.md) · [ROM addresses, measurements and calculations](../../docs/references/zx81-display-source-map.md)

## Standard-library model

From the repository root with Python 3.11 or later, run

```bash
python experiments/zx81-display-file/display.py
```

Compare display file sizes after moving to the last column and printing one space. Then compare the first and last clear with the larger memory limit. The scroll counts are cumulative. The last trial prints an inverse A to exercise a nonzero display code.

`Chars` counts character fetches across all eight passes per row. `HALTs` counts first encounters with row terminators. `Idle` counts the further four-clock fetch cycles spent halted. `Line T` gives Z80 clocks from one scan line start to the next. The last two columns apply only to the one-byte insertion path of `CLS`.

The model assumes a two-row lower screen and an empty program with four bytes copied beyond the display file per insertion. It models the operations in this sequence, including the original ROM's choice at `RAMTOP = 4D00`. It assumes room for all edits and omits BASIC parsing, allocation failures and full-frame scheduling.

## Optional ROM trace

Use a POSIX environment with a C11 compiler named `cc`. Download the raw versions of [the two ROMs and CPU header](../../docs/references/zx81-display-source-map.md#inputs) to a separate directory. The script checks their hashes, builds in a temporary directory and downloads nothing.

```bash
python experiments/zx81-display-file/verify/trace.py \
  /path/to/zx81v1.rom /path/to/zx81.rom /path/to/z80.h
```

Both revisions should agree at `4400`, `4CFF`, `4D00` and `8000`. The middle pair straddles the comparison by one byte. The verifier compares the entire display file, scan counts, line intervals, insertion calls and block copy counts. It also reports the clocks measured in the three clears.

This is a CPU simulation with a partial model of the display hardware. It checks the consequences of the opcode substitution and interrupt wiring supplied by the harness. It cannot independently verify those connections, measure a physical television signal or benchmark a complete BASIC program.
