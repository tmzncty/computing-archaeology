# Eight queens, four drives and a C64

Could four 1541s help a C64 finish a calculation sooner, including setup and the return trip? This new program puts eight queens on eight columns and ten rows. Each pair of empty rows defines one of [45 independent searches](jobs.svg).

[Article](../../docs/io/could-a-c64-keep-four-drives-busy.md) · [Sources and timings](../../docs/references/1541-four-source-map.md)

## Check the recorded runs

From this directory, with Python 3.10 or later, run

```sh
python board.py
```

This counts the placements by coordinates, checks the subtotals and progress in [trials.csv](trials.csv) and prints the five timings. Timing comes from VICE. Python does no cycle estimation.

## Run the C64 program

Use ca65 and ld65 from cc65. The default is four drives. Add `-D DRIVES=0` through `-D DRIVES=3` to the assembler command to try fewer.

```sh
ca65 four.s -o four.o
ld65 -C ../1541-team/team.cfg -o four.prg four.o
```

Use a fresh PAL C64C in VICE with [these ROMs](../../docs/references/1541-team-source-map.md#inputs). Configure consecutive true 1541 drives starting at 8, through 11 for the default build. Disable virtual device traps and filesystem devices. Leave all drives idle with no disks mounted. Inject the PRG into C64 memory and `RUN` it. The program prints the following counts.

```text
EIGHT QUEENS ON AN 8 BY 10 BOARD

C64        1546
1541 NO. 8   1776
1541 NO. 9   1662
1541 NO. 10   1586
1541 NO. 11   1258

TOTAL      7828
```

The program takes over drive buffer 2 and temporarily changes listen addresses. If interrupted, reset all emulated drives before retrying. A missing or incompatible unit can stall a bus transaction.

## Capture new measurements

Use Python 3.10+, ca65, ld65 and VICE 3.9's console-capable `x64sc` on PATH. Supply the four ROM files locally. If needed, append `--data-dir /path/to/usr/share/vice` to the Python command before redirecting output.

```sh
python verify/trace.py /path/to/roms > observed.csv
diff -u trials.csv observed.csv
```

An optional separate check exercises the drive ROM's address selection for all 256 possible port bytes.

```sh
python -m pip install py65==1.2.0
python verify/address.py /path/to/roms/dos1541-325302-01+901229-05.bin
```

These tests measure one search with matching emulated drives. They cannot establish physical bus reliability, speedups on other workloads or historical use of this four-drive program.
