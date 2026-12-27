# One C64, two 1541s and a single upload

[Article](../../docs/io/how-two-1541s-heard-one-command.md) · [Sources and trace boundaries](../../docs/references/1541-pair-source-map.md)

Can two drives receive the same code, take different jobs and return separate results? This new program divides eight queens by the starting column. It tests how a drive that is still computing affects the next command on a shared serial bus.

## Replay the experiment

From the repository root, using Python 3.11 or later, run

```bash
python experiments/1541-pair/bus.py
```

The standard-library replay models the two LISTEN bytes and the ROM's response to a mismatch during a single attention interval. It checks the three traces in [trials.csv](trials.csv) and derives the expected counts by enumerating column permutations using the [earlier reference solver](../1541-queens/queens.py). The timing comes from VICE. The replay does no cycle simulation.

## Build the C64 program

Enter `experiments/1541-pair`. Use the [cc65 tools](https://cc65.github.io/) to assemble and link the program. Keep the adjacent [one-drive experiment](../1541-team/) in place for its search and linker configuration.

```bash
ca65 pair.s -o pair.o
ld65 -C ../1541-team/team.cfg -o pair.prg pair.o
```

Use a fresh VICE session with a PAL C64C and **two** 1541s at devices 8 and 9. Turn on true drive emulation for both, disable virtual device traps, leave both disks unmounted and use PRG injection to load the program directly into C64 RAM. Type `RUN`. The program assumes those two devices, free drive buffers, the default user jump tables and no other bus activity.

```text
EIGHT QUEENS / THREE PROCESSORS

C64         34
1541 NO. 8  20
1541 NO. 9  38
TOTAL       92
```

The default is mode 2. For comparison, add `-D MODE=0` or `-D MODE=1` to the assembler invocation.

| Mode | Uploads | Starts | Device 9 listens as 8 |
|---:|---:|---:|---|
| 0 | 2 | 2 | Never |
| 1 | 2 | 1 | For the launch |
| 2 | 1 | 1 | For the upload and launch |

Modes 1 and 2 intentionally change a drive's listen address in RAM. The uploaded routine restores it on entry. An interrupted run can leave both drives listening as 8 or the host waiting indefinitely. Start a fresh session after any failure. This is an emulator experiment and has no disk writes.

## Regenerate the data

Use the four local [ROM files from the one-drive trial](../../docs/references/1541-team-source-map.md#inputs) with `ca65`, `ld65` and the console-capable VICE 3.9 `x64sc` on your path. From this directory run

```bash
python verify/trace.py /path/to/roms > observed.csv
diff -u trials.csv observed.csv
```

If using an unpacked VICE package, add `--data-dir /path/to/usr/share/vice` before the redirection. The script uses temporary directories, a fixed seed, a cycle ceiling and a process timeout. It first tests addressing the drives consecutively. Then it runs each schedule with and without extra observation stops and checks both copies of the code against the assembled payload. The monitor format and exact cycle counts depend on the VICE build and emulated machine configuration.

The results demonstrate overlapping work under these conditions. They cannot establish reliable delivery across arbitrary drive revisions, peripheral combinations or real cables.
