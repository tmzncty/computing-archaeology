# A C64 and four 1541s draw the Mandelbrot set

Can the time saved on arithmetic pay for 1,600 bytes of replies? This new 6502 program runs the same view on a C64 alone and with four idle drives. A second four-drive build changes how often the C64 asks for pixels.

![Finished screen from VICE](mandel.png)

[Article](../../docs/io/painting-mandelbrot-with-four-1541s.md) · [Sources and machine settings](../../docs/references/1541-mandelbrot-source-map.md) · [Screen sequence](progress.gif)

## Check the picture without an emulator

Run `python mandel.py` here with Python 3.10 or newer. It reconstructs the worker bytes and bitmap, compares fixed and floating point and checks the progress and timings recorded in [trials.csv](trials.csv). The cycle counts come from VICE.

## Draw it on the C64

Use ca65 and ld65 from cc65 in this directory.

```sh
ca65 mandel.s -o mandel.o
ld65 -C mandel.cfg -o mandel.prg mandel.o
```

Use a fresh PAL C64C in VICE with the [specified ROMs](../../docs/references/1541-team-source-map.md#inputs). Set units 8, 9, 10 and 11 to 1541 with true drive emulation. Disable virtual device traps, filesystem devices and drive idle shortcuts. Leave the drives empty. Inject `mandel.prg` into C64 RAM and enter `RUN`.

The C64 draws thin stripes. The drives fill the gaps in order. A black border means the picture is complete. Press space to return to BASIC. A red border indicates a transfer error. A missing device can also stall the program. Reset all units after an interruption because they can still share a listen address.

| Extra flag for ca65 | Configuration |
|---|---|
| None | Four drives, five rows per read |
| `-D BATCH=1` | Four drives, one row per read |
| `-D SOLO=1` | C64 alone, no drives required |

## Repeat the measurements

Supply the four ROM files locally. Put ca65, ld65 and VICE 3.9's console-capable `x64sc` on PATH. Add `--data-dir /path/to/usr/share/vice` before the redirect if needed.

```sh
python verify/trace.py /path/to/roms --frames frames > observed.csv
diff -u trials.csv observed.csv
```

The verifier runs six cold boots and checks all 8,000 bitmap bytes each time. The detailed four-drive runs also compare each program copy, each machine's output and each incoming reply against the expected bytes. The optional `--frames` directory gets 19 PNGs from the five-row run. The last is [mandel.png](mandel.png). To assemble the time-compressed playback with ImageMagick, run

```sh
convert -delay 24 frames/frame0?.png -delay 45 frames/frame1[0-7].png -delay 260 frames/frame18.png -loop 0 progress.gif
```

This is a 24-step fixed-point approximation with 160 × 100 samples after reflection. It tests a specific workload and matching emulated drives. Performance on physical hardware and historical use of this four-drive scheme remain unverified.
