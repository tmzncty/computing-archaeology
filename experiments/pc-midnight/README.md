# Who gets midnight?

[Article](../../docs/architecture/why-the-floppy-driver-kept-the-date.md) · [Evidence and assembly notes](../../docs/references/pc-midnight-source-map.md)

## Default run

Run from the repository root with Python 3.11 or later. The model needs only the standard library.

```bash
python experiments/pc-midnight/midnight.py
```

A simulated BIOS clock starts one tick before rollover. The three runs change only the first reader. The DOS clock routine and the removable-media check each preserve the change to day 101. A direct caller that ignores the flag leaves DOS on day 100. A second comparison places one tick of elapsed time early in the day or across midnight.

The 1,573,040-tick limit, hundredths conversion and media thresholds follow the cited code. The starting date, access times, read order and absence of intervening activity are synthetic. The media path assumes the same drive without a change line and a fixed saved access time. A fifth zero-delta check with a counter initially at zero returns uncertainty. The model omits new access recording, setting the clock, date overflow, electrical timing and physical media changes.

## Optional instruction-level check

This separate check needs GNU binutils with x86 support and Unicorn. It was run with GNU binutils 2.44 and Unicorn 2.1.4. The default model and CI require neither. Use the two local PCjs images linked in the [1981 image table](../../docs/references/pc-serial-timeout-source-map.md) and a local checkout of [Microsoft's MS-DOS archive at this revision](https://github.com/microsoft/MS-DOS/tree/2d04cacc5322951f187bb17e017c12920ac8ebe2). The script reads the files locally and downloads nothing.

In an isolated Python environment, substitute the three local paths.

```bash
python -m pip install unicorn==2.1.4
python experiments/pc-midnight/verify/trace.py \
  /path/to/MS-DOS/v4.0/src/BIOS \
  /path/to/PCBIOS-REV1.json5 /path/to/PCBIOS-REV2.json5
```

The verifier accepts the named JSON5 dumps or their decoded binary images. It assembles two source excerpts in a temporary directory, runs the clock reader before the event, injects one `INT 08h` and directs the later `INT 1Ah` calls to the ROM. It supplies interrupt frames, skips the user `INT 1Ch` callback and stops each DOS excerpt at its output boundary. It checks the tick and flag in memory, the returned clock packet, the disk decision when applicable and the final cleared flag.

Each image should give days 101, 101 and 100 at 00:00:00.00 for the three midnight cases. The control goes from tick 1,000 to 1,001 and returns 00:00:54.98 with the disk presumed unchanged. The experiment exercises selected instructions and a simulated interrupt. It cannot establish how often real machines lost a day or whether someone actually exchanged a disk.
