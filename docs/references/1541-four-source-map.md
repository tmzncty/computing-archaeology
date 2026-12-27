# Four device numbers and five counters

[Article](../io/could-a-c64-keep-four-drives-busy.md) · [Experiment](../../experiments/1541-four/) · [Observations](../../experiments/1541-four/trials.csv)

## Why four drives?

Commodore describes a single daisy chain. The cable from the computer goes to either socket on the first 1541. Its [second socket](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=10) takes the cable to the next unit. The [drive manual, p. 4](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=7) allows five drives and one printer. The [C64 Programmer’s Reference Guide, p. 362](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-06-input_output_guide.pdf#page=28) gives a limit of five devices. Four drives and a C64 fit either account. The emulator cannot settle how much electrical load a physical bus can carry.

Creative Computer Systems made a useful distinction in its [advertisement for The Clone Machine, *TPUG Magazine*, June 1984, p. 62](https://www.tpug.ca/tpug-media/tpugmag/TPUG_Issue_04_1984_Jun.pdf#page=64). Item 9 promises “Supports up to four drives”. Item 2 says “Copy with one or two drives”. The advertisement establishes what the company offered C64 owners. It leaves open how many processors worked at once.

Four has a more precise meaning at power-up. The [1541 manual, p. 40](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=43) assigns the two jumpers weights of one and two above the factory number 8. Gerald Neufeld’s [1984 guide, p. 277](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=277) shows both board layouts and all four settings. Software can [change a number temporarily](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=95).

In DOS 325302-01 + 901229-05 the [ten instructions at `$EB3A–$EB4A`](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/dskint.sf.s#L153-L162) read port B at `$1800`. A mask, one shift and three rotates bring PB5 and PB6 into bits 0 and 1. The ROM forms the TALK byte first and derives LISTEN by XOR with `$60`. We checked every possible port byte by running this sequence in py65, stopping at `$EB4B` and reading [the two RAM locations](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ramvar.sf.s#L22-L23).

| PB6 PB5 | Device | LISTEN at `$77` | TALK at `$78` |
|---|---:|---|---|
| 00 | 8 | `$28` | `$48` |
| 01 | 9 | `$29` | `$49` |
| 10 | 10 | `$2A` | `$4A` |
| 11 | 11 | `$2B` | `$4B` |

[Verify the ten instructions](../../experiments/1541-four/verify/address.py) with the archived binary. The port is a byte in memory for this test. It isolates the address calculation from the rest of startup.

## What crossed the bus?

Use the [pinned ROMs and toolchain](1541-team-source-map.md#inputs) and the [source reconstruction for 325302-01 + 901229-05](1541-pair-source-map.md#machines-and-programs). With Debian cc65 2.19 the default [four-drive build](../../experiments/1541-four/four.s) is 962 bytes including the load address, SHA-256 `d262bf2c90877ea1da591f98ff5ecdd22c3d5dc0d53ed4ca459e80811ed04479`.

1. Send `4D 2D 57 77 00 01 28` on channel 15 to each additional drive, 9 through 11. This `M-W` puts `$28` in the listener slot only. See the [shared upload routines](../../experiments/1541-pair/broadcast.inc).
2. Address 8 for six `M-W` commands, five with 32 bytes each and one with 21. The addresses run from `$0500` in steps of `$20`. Each command also takes a six-byte header. Send `55 33` (`U3`) to the same listeners.
3. After the local search, send `4D 2D 52 D0 05 02` separately to units 8 through 11. The [memory read handler](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/memrw.s#L23-L45) takes the length from the command. See also the [command channel](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/tst2.s#L442-L456) and [end of the response](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/tst4.s#L80-L112). Read low byte, high byte and carriage return, then untalk. The program checks the final `$0D` and KERNAL status `$40`, adds the word and allows a 256-iteration decrement loop between talkers.

The four-drive worker occupies `$0500–$05B4`. Its 38 bytes of data at `$05D0–$05F5` leave 37 bytes unused in the page. The C64 uses `$C000–$C025` for the same layout. In order these are a 16-bit count, two gaps, four arrays of eight bytes each, a temporary queen bit and a completed-job count.

## Which boards count?

In [rectangle.inc](../../experiments/1541-four/rectangle.inc) each gap records how many occupied rows precede an empty row. For `0 ≤ a ≤ b ≤ 8`, the empty rows in the [figure](../../experiments/1541-four/jobs.svg) are `a + 1` and `b + 2`. Thus `(4, 4)` means rows 5 and 6. A leading gap has no attacks to shift and a trailing gap has no later queen to affect. Count all distinct placements, including reflections.

Number the pairs from zero in lexicographic order. With N drives, assign job j to worker `j mod (N + 1)`. Drive 8 starts at worker 0 and the C64 is always worker N. The independent [Python solver](../../experiments/1541-four/board.py) uses sets of columns, row sums and row differences to check each subtotal.

## Reading the trace

The [capture script](../../experiments/1541-four/verify/trace.py) builds N = 0 through 4. Each build gets two cold starts in VICE 3.9 with the same [PAL C64C ready state](1541-team-source-map.md#start-state), seed 1541 and no disk. For units 8 through 11 it selects type 1541 for the first N units and type 0 for the others. Each active unit uses true drive emulation, idle method 0, virtual device traps off and IEC filesystem device off.

All timestamps are monitor stopwatch readings at **C64** breakpoints. Subtract `main` from `done`. Blank counters before the search may contain uninitialized RAM.

| Label | What the monitor observes |
|---|---|
| `main` | Entry via BASIC `SYS 2061`. Check individual address pairs. |
| `install` | Address changes complete, before code transfer. |
| `launch` | Code sent. Check common LISTEN and distinct TALK bytes before issuing `U3`. |
| `local` | About to load the C64 worker number. |
| `job_end` | Host job counter just incremented. Check every host subtotal in every build. Retain all nine snapshots of the five counters in the four-drive CSV section. |
| `join` | Local search returned, before collecting results. |
| `added` | One reply added to the running sum. |
| `done` | Sum in RAM, before comparison with 7,828. Check addresses, completed jobs, counters, received words and sum. |
| `success` | Printing finished. Save and compare the worker code on each drive with the assembled segment. |

The second start keeps only `main`, `done` and `success` and must reproduce those rows exactly. Monitor reads sample the drives at host stops. They give evidence of overlapping searches without adding serial transactions to the timed program.
