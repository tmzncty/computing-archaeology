# Can a C64 and its 1541 finish sooner together?

[Article](../../docs/io/when-the-c64-waited-for-its-drive.md) · [Sources and timing boundaries](../../docs/references/1541-team-source-map.md)

The C64 runs three complete eight queens searches on its own. It then installs a 100-byte routine in drive RAM once and repeats the same three searches with the drive. Each processor gets a different set of columns for the first row. The computer reads one count per run and adds it to its own.

## Replay the observations

From the repository root with Python 3.11 or later, run

```bash
python experiments/1541-team/share.py
```

This uses the standard library, the [previous puzzle model](../1541-queens/queens.py) and [captured monitor data](trials.csv). It counts legal prefixes for each processor, checks the final scores against an independent permutation search and compares cumulative elapsed cycles. It also checks that both counters advance during the first even split and that attention waits during the five-column drive job.

A negative saving means the C64 alone finished sooner. In the A–D trial, sharing costs 101,507 extra cycles for one search. Three searches save 71,617 cycles together. Each batch pays for one upload. The clock excludes loading the C64 program and printing the results.

## Build and run the PRG

From this directory, use the [cc65 tools](https://cc65.github.io/).

```bash
ca65 team.s -o team.o
ld65 -C team.cfg -o team.prg team.o
```

Use a fresh PAL C64C in VICE with a standard 1541 at device 8, true drive emulation enabled, virtual device traps disabled and no disk mounted. Load the PRG directly into C64 RAM using PRG injection and run it from BASIC. The program expects buffer 2 and the default user command table. It writes drive RAM. Use a dedicated emulator session with no open files or other disk activity.

The default build prints the final counts after checking all three shared runs.

```text
EIGHT QUEENS  /  THREE RUNS

SOLO C64      92
SHARED C64    46
SHARED 1541   46
TOTAL         92
```

Try adding `-D DRIVE_MASK=31` to the assembler command to give the drive A–E, or `-D DRIVE_MASK=60` for C–F. Bit zero selects column A. Expect 28 + 64 or 24 + 68. A mask that gives one processor no work is rejected. The program has no watchdog for a missing bus response.

## Repeat the timed runs

Use `ca65`, `ld65` and the console-capable `x64sc` from VICE 3.9 on your path. Place the four [pinned ROM files](../../docs/references/1541-team-source-map.md#inputs) together. Run from this directory.

```bash
python verify/trace.py /path/to/roms > observed.csv
diff -u trials.csv observed.csv
```

For a locally unpacked VICE build, add `--data-dir /path/to/usr/share/vice` before redirecting the output. The script checks the input hashes, builds in temporary directories and starts a fresh emulator for each run. It uses the VICE 3.9 text monitor format. Its cycle limit and process timeout bound a failed trial.

The monitor records host timestamps and samples drive RAM. Neither machine receives answers from the monitor. Cycles can depend on emulator version, video standard, interrupts and the moment at which the code starts. A changed trace needs interpretation. The measurements cannot establish physical bus margins or speedups for other workloads.
