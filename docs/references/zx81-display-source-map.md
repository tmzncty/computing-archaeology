# Following a ZX81 blank row through RAM and ROM

[Article](../interaction/what-did-a-blank-line-save-on-the-zx81.md) · [Experiment](../../experiments/zx81-display-file/)

## Inputs

Use the two 8,192-byte images below. The same bytes are available from the [Sinclair ZX81 ROM directory at k1.spdns.de](https://k1.spdns.de/Vintage/Sinclair/80/Sinclair%20ZX81/ROMs/), under version 1 “standard” and version 2 “improved”. The hashes identify the copies checked in this investigation.

| Input | SHA-256 |
|---|---|
| [Standard ROM](https://github.com/proteanthread/ZX-81-ROMS/blob/b1901c18d5c7151b90ddc6c8f245b47eec68872d/zx81v1.rom) | `dae1906d2ef01acb3fffd0994b0cd5d551b5b354ae6bede0f16c6fb4ee2a2177` |
| [Improved ROM](https://github.com/proteanthread/ZX-81-ROMS/blob/b1901c18d5c7151b90ddc6c8f245b47eec68872d/zx81.rom) | `14ad84f4243efcd41587ff46ab932d11087043e8d455a1ed2a227b9657828dfa` |
| [Chips Z80 core](https://github.com/floooh/chips/blob/7ef8776f637a6424ac615da64de6b968b06de791/chips/z80.h) | `6ca70ffd91b1bdbaf00f7a41e7092b326145fd1c95dcdd7bb01183370de734f3` |

The [annotated listing](https://retroisle.com/sinclair/zx81/Technical/Firmware/ZX81-ROMdisassembly.php) describes the improved ROM. The offsets below work for both images. All machine addresses are hexadecimal. File offset zero maps to address `0000`.

## Reconstruct the file

Read Sinclair's [memory layout](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=173), [display file description](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=174) and [system variables](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=179) together. The little-endian words at `400C` and `4010` give `D_FILE` and `VARS`. Subtract the first from the second. This counts the leading newline and all 24 row terminators. The word at `401C` gives `STKEND`. The byte at `4022` gives `DF_SZ`, the number of lower rows.

The [harness](../../experiments/zx81-display-file/verify/video.c) starts with zeroed RAM. It supplies `RAMTOP` at `4004` instead of probing installed memory. It runs each case in a new process and uses the same RAM throughout that case.

| Entry | What to inspect |
|---|---|
| `03E5` | Start after memory sizing. Stop before `0416`, the mode selection call. The ROM sets up the stack, interrupt mode 1 and the 25-byte file at `407D`. |
| `0A2A` | Call `CLS` twice. At `0A37` the ROM reads `4005`. At `0A3A` it compares with `4D`. The carry branch leads to `0A52` for the short representation. |
| `08F5` | Supply `BC = 001F` for row 0, column 31. `0918` locates the character position and can open space before it. |
| `07F5` | Supply `A = 00` for one space. Check all bytes again before scrolling. |
| `0C0E` | Scroll 23 times. Inspect after calls 1, 22 and 23. Call `CLS` once more. |
| `08F5` then `07F5` | Finally use `BC = 0000` and `A = A6` to check a nonzero character. |

Each direct call puts a synthetic return to `3000` on the existing stack. Timings start at the first opcode fetch of `CLS` and stop at the return target fetch. They exclude the calling instruction. The trace skips BASIC parsing, prompt handling and display service during edits.

## Account for the block moves

At `099B` the ROM requests one byte. At `09AA` it executes `LDDR`, copying from high addresses down to low ones so each byte can move up one address without losing the next source byte. Count re-fetches at `09AA`, one per copied byte. This excludes pointer maintenance, writes of new spaces and forward moves on the short-file path.

The empty-program fixture has `STKEND = VARS + 3`. The copy includes the endpoint, giving four bytes from `VARS` through `STKEND`. When expanding a row, the bytes already inserted in it sit to the left of the next insertion. The suffix moved each time still includes that row's terminator, all lower rows and those four bytes.

| Starting layout | Bytes moved by one insertion in successive rows | Total for 32 insertions per short row |
|---|---|---:|
| All 24 rows short | 28 down to 5 | `32 × 24 × (28 + 5) / 2 = 12,672` |
| Top 22 short, bottom two padded | 92 down to 71 | `32 × 22 × (92 + 71) / 2 = 57,376` |

The second case includes 64 additional spaces in every move. The last two rows need no insertion. For other programs the tail can be larger. Changing the model's `tail` by one adds one byte per insertion.

## Account for the scan lines

For each snapshot set `HL = D_FILE OR 8000` and enter `0281`. Stop before `028B`. This reproduces the central display call through `02B5` without simulating the top and bottom margins. The first delimiter belongs to a setup line with `B = 25`. Exclude it from the 192 lines of text.

The harness mirrors display reads from `C000–FFFF` onto `4000–7FFF`. During an M1 instruction fetch in that range, it substitutes zero for character bytes with bit 6 clear. The CPU core re-fetches the halt opcode while halted. Those fetches are counted separately from the first encounter with each delimiter. Address bit 6 drives the active-low interrupt input. See [Ornstein on the bus signals](https://timexsinclair.com/article/perceptions-5/index.html) and [Rigter on the order of operations](https://www.timexsinclair.com/article/zx-81-video-display-system-part-1/index.html).

The trace marks a line start when the CPU fetches the first byte at `HL` outside the halted state. It checks the interval to `0038` on every text line and both extremes of the 191 intervals between starts.

| Segment | Z80 clock periods |
|---|---:|
| First row fetch through final halted fetch | 34 × 4 = 136 |
| Mode 1 interrupt response to first fetch at `0038` | 13 |
| Repeat the row, `0038` via `0045` to the next row fetch | 4 + 10 + 10 + 5 + 12 + 9 + 4 + 4 = 58 |
| Advance a row, `0038` via `003C` to the next row fetch | 4 + 10 + 10 + 4 + 5 + 8 + 9 + 4 + 4 = 58 |

On a repeat the handler discards the stacked address in `DE`. On an advance it pops that address into `HL`. The final interrupt exits to the caller. The 207-clock interval concerns the central ROM loop. The experiment does not measure the ULA's independent sync counter, model individual pixels or reconstruct a complete television frame.
