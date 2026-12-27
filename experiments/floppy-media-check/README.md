# Can DOS trust a matching floppy serial number?

[Article](../../docs/memory/why-a-matching-floppy-serial-meant-unknown.md) · [Source map and assembly boundaries](../../docs/references/floppy-media-check-source-map.md)

## Default run

From the repository root, use Python 3.11 or later with the standard library.

```bash
python experiments/floppy-media-check/media_check.py
```

Two synthetic readings a month apart produce the same DISKCOPY serial, `13E70201`. The next five rows assume an active change indication. Compare the first two rows to see what a pending write to A changes. Move the update to B in the third row. The last three rows hold a different serial and a dirty A buffer constant. A dash means the driver never compared the serial. On a drive switch, moving from 36 to 37 ticks makes a difference.

The model assumes working change-line support, a clear saved change flag, successful reads, a previously saved serial, signature 29h and an ordinary subsequent access with no label override. Timer controls use positive same-day differences since the requested drive's saved access. See the [midnight experiment](../pc-midnight/) for zero deltas and rollover.

The cache is a list of local buffers. Each row starts fresh. “Keep” means return from this check, “rebuild” means take the new-disk path without a dirty conflict, and “disk change error” names a branch. The model omits physical motion, I/O failures, retries, other boot formats and actual writeback. It cannot establish historical swap rates, duplicate frequencies or data loss.

## Optional instruction check

Use a local checkout of [Microsoft's MS-DOS archive at this revision](https://github.com/microsoft/MS-DOS/tree/2d04cacc5322951f187bb17e017c12920ac8ebe2), GNU binutils with x86 support and an isolated Python environment. Tested with binutils 2.44 and Unicorn 2.1.4. The verifier reads local files only.

```bash
python -m pip install unicorn==2.1.4
python experiments/floppy-media-check/verify/trace.py /path/to/MS-DOS/v4.0/src
```

Expect the same serial twice, then SI values `0000`, `FFFF` and `FFFF` for equality, low-word mismatch and high-word mismatch. The verifier compares twelve single-buffer cases with the model. The [extraction notes](../../docs/references/floppy-media-check-source-map.md#what-the-verifier-extracts) list the omitted routines and substituted addresses.
