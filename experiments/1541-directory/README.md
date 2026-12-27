# Why did LIST 4 miss five files?

[Article](../../docs/io/why-list-4-missed-five-commodore-files.md) · [Source map and trace boundaries](../../docs/references/1541-directory-source-map.md)

## Standard-library model

From the repository root use Python 3.11 or later.

```bash
python experiments/1541-directory/directory.py
```

The model uses the fifteen filenames and block counts in the archived 1540024-02 demonstration directory. It builds the drive stream, rebuilds BASIC links at `$0801` and applies the two stages of the C64 listing algorithm. Compare `LIST 4`, `LIST 13` and `LIST 14`. Move a four-block file to the front of `DEMO` to see why the original order matters.

This model covers ordinary closed PRG files with simple uppercase names like those on this disk. It assumes the volume header and free count of that image. It omits name matching, control codes inside filenames, other file types and the screen editor.

## Optional two-processor ROM check

Use local copies of [the four ROMs and demonstration disk](../../docs/references/1541-directory-source-map.md#inputs). In an isolated Python environment run

```bash
python -m pip install py65==1.2.0
python experiments/1541-directory/verify/trace.py \
  /path/to/dos1541-325302-01+901229-05.bin \
  /path/to/dos1541ii-251968-03.bin \
  /path/to/basic-901226-01.bin /path/to/kernal-901227-03.bin \
  /path/to/1541-demo.1540024-02.d64.gz
```

The verifier checks the hashes, reads the disk directory and feeds its entries to the drive routines. It then passes the output to the host ROMs. It downloads nothing and writes no disk image. Both drive revisions should produce the same 544 bytes. Expect 17, 0, 11, 4 and 11 lines for the five listing trials. The verifier also alters individual link bytes in memory and tests the absolute load destination.

The simulated processors run sequentially. The harness supplies selected disk records and substitutes bytes for serial transfers. The results check the firmware's formatting, load and listing behavior. They cannot establish transfer rates, mechanical timing or the contents of every test disk sold with a 1541.
