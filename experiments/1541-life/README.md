# Can a glider cross a serial cable?

Five processors update five strips of a 40 × 25 Life board. Each strip needs two rows of old cells from its neighbors. Does sending just those rows make the four drives worth using?

[Article](../../docs/io/can-a-glider-cross-a-serial-cable.md) · [Sources and timing boundaries](../../docs/references/1541-life-source-map.md) · [Diamond animation](diamonds.gif)

## Try the model

From this directory run `python life.py` using Python 3.10 or later. It compares gliders with and without working boundaries, then checks the final board hashes and cycle totals from [trials.csv](trials.csv). Timings come from VICE.

## Build and run the programs

Use ca65 and ld65 from cc65. The default program runs 64 generations of mirrored diamonds.

```sh
ca65 life.s -o life.o
ld65 -C ../1541-team/team.cfg -o life.prg life.o
```

| Extra flags for ca65 | What to watch |
|---|---|
| `-D MODE=0` | Solo C64 calculating all five strips |
| `-D MODE=1` | Send the entire board to the drives every turn |
| None | Each drive retains its own cells after the seed |
| `-D DEMO=0 -D STEPS=24` | [Five gliders change color as they cross strips](gliders.gif) |
| `-D DEMO=0 -D STEPS=24 -D MODE=3` | [The same gliders freeze into blocks](cut.gif) when the receivers discard the outside rows |

Use a fresh PAL C64C in VICE with [these ROMs](../../docs/references/1541-team-source-map.md#inputs). For the drive builds enable true 1541 emulation on units 8 through 11, turn off virtual devices, filesystem substitution and drive idle shortcuts, and leave all drives empty. Inject the PRG into C64 RAM and type `RUN`. Press space after the last generation to return to BASIC.

A red border indicates a transfer error. A missing device can stall a transaction. **Reset all drives after any interruption** because their listen addresses can still be identical. The program uses idle drive buffer RAM and restores individual addresses on normal completion.

## Reproduce the measurements and animations

Supply the four ROMs locally. Put ca65, ld65 and a console-capable VICE 3.9 `x64sc` on PATH. Add `--data-dir /path/to/usr/share/vice` before redirection if needed.

```sh
python verify/trace.py /path/to/roms --frames frames > observed.csv
diff -u trials.csv observed.csv
```

This starts ten fresh machines, two per trial. The optional `--frames` argument saves 115 VICE screenshots. To assemble the playbacks with ImageMagick, use

```sh
convert -delay 18 frames/diamonds/frame*.png -loop 0 diamonds.gif
convert -delay 24 frames/edges/frame*.png -loop 0 gliders.gif
convert -delay 24 frames/cut/frame0[0-2].png -delay 528 frames/cut/frame03.png -loop 0 cut.gif
```

Playback delays are for viewing. In the control the board stops changing at generation three, so the last frame is held. The programs test a new design on matching emulated drives. They do not establish physical timing or historical use of four 1541s for Life.
