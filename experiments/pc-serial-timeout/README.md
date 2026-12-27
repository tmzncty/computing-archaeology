# Did the PC hand the byte to the UART?

[Historical question and results](../../docs/io/why-the-first-pc-could-miss-a-serial-timeout.md) · [Manual pages and image identities](../../docs/references/pc-serial-timeout-source-map.md)

## Default experiment

From the repository root, run with Python 3.11 or later.

```bash
python experiments/pc-serial-timeout/serial_timeout.py
```

The model asks what a caller can infer from bit 7 of AH after sending one character with the original PC BIOS. Read the last two columns together. The April DSR timeout and successful send both clear the timeout bit. Only the successful call writes the character.

The modem status register (MSR) and line status register (LSR) readings are synthetic and constant during a call. Each wait can therefore be reduced to a single test. DSR and CTS are MSR bits 5 and 4. THRE, the transmit holding register empty signal, is LSR bit 5. The two DSR masks come from the preserved routines. The model assumes a configured first port and ignores unrelated interrupts, cable voltages, elapsed time and subsequent transmission.

## Optional verification with preserved firmware

The default path needs neither a ROM nor an emulator. To repeat the separate instruction-level experiment, use local copies of the two images identified in the source map. The verifier accepts the PCjs width-8 JSON5 files or their decoded 8 KiB binary contents. It checks the two known digests before execution. No downloads occur in the script.

In an isolated Python environment with the optional Unicorn package, run the following from the repository root, substituting the paths to the input files.

```bash
python -m pip install unicorn==2.1.4
python experiments/pc-serial-timeout/verify/rom_trace.py /path/to/PCBIOS-REV1.json5 /path/to/PCBIOS-REV2.json5
```

The harness starts at `F000:E739` with `AX=0141h`, `DX=0`, a first-port address of `03F8h` in the BIOS data area and a synthetic interrupt return frame. It counts reads, records writes and checks that execution returns to the supplied address within an instruction budget. The two runs should differ on the first row only, returning `5041` and `8041`. Neither first row should show `3F8=41`.

This runs one routine in a 16-bit x86 emulator. It omits the boot process, a physical UART and a peer. The recorded read counts cannot establish hardware timing, and a write to the holding register gives no receipt from the far end.
