# What did the Apple II bell return?

[Article](../../docs/interaction/what-did-the-apple-ii-bell-return.md) · [Sources, file offsets and trace boundaries](../../docs/references/apple-ii-bell-source-map.md)

## Default run

From the repository root, use Python 3.11 or later with the standard library.

```bash
python experiments/apple-ii-bell/bell.py
```

Watch for 64 writes in Convert and 128 accesses after changing only the addressing mode with X still zero. Each indexed store now selects the speaker switch twice. Compare the two silent returns at the end. The caller uses the processor's zero flag to decide whether to ask for a key again.

The model counts cycles under the original NMOS 6502 instruction timings. It assumes no interrupts, no page crossings on taken branches and binary subtraction. The manual example assumes absolute addressing for the counter. Rates use a constant nominal clock. The output describes digital transitions only and produces no audio.

## Optional bus trace

Use a POSIX environment with a C99 compiler named `cc`. Supply local copies of [the pinned inputs](../../docs/references/apple-ii-bell-source-map.md#inputs). The script checks their hashes, compiles a temporary verifier and runs it on the Monitor and excerpts extracted from the disk. It downloads nothing and leaves the inputs intact.

```bash
python experiments/apple-ii-bell/verify/trace.py \
  /path/to/Apple2.rom /path/to/ProDOS_1.0.1_filer.po /path/to/m6502.h
```

Repeat with `Apple2_Plus.rom`. For either ROM expect 192 Monitor reads. The Convert caller reaches `$4989` with the original bell, `$499E` with a bare return and `$4989` with a load of zero followed by a return. The verifier checks the full access sequence and the exit flags. A 200,000-cycle cap bounds each trial.

The CPU core supplies bus transactions. The harness models no video, keyboard hardware, acoustic response or complete operating system. The two silent returns, the indexed stores and the manual reconstruction are controlled changes to copies in memory.
