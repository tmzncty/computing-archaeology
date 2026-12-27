# What did a blank line save on the ZX81?

On a 1K Sinclair ZX81, clear the screen and print one space in the top right corner. The screen still looks blank. The display file has grown by **32 bytes**.

Now try the reverse puzzle. Fit the 16K RAM pack, clear the screen and scroll an empty picture upwards 22 times. You have recovered 704 bytes. Can BASIC run any faster while the machine draws all those empty lines?

The answer depends on which job the Z80 is doing. The same processor edits the display file and then, quite literally, jumps into it.

## Historical record

### Two ways to leave the television blank

Sinclair's manual offers a choice. In `SLOW` mode the ZX81 maintains the picture while a program runs. In `FAST` it suspends the picture during computation. Steven Vickers describes the television going grey during a counting program and the result appearing at the end. Even in `FAST`, the picture can return while `INPUT` waits for a key. His estimate of about four times the speed applies to switching modes.[^fast]

In `SLOW`, the application gets time in the margins above and below the text area. The 24 text rows between them have their own schedule. A blank row **inside** that area still goes through the text display routine.[^margin][^video]

The manual calls the memory copy of the picture the *display file*. It starts with a newline. Each of the 24 rows holds up to 32 character codes and ends with another newline. Trailing spaces can be left out. On a small machine, `CLS` leaves just the 25 delimiters. Above a memory threshold it normally fills every row with spaces.[^file]

```text
                      leading byte       first row          next row
Collapsed                    76              76                76     ...
One space at column 31       76     [32 zero bytes] 76         76     ...
Padded                       76     [32 zero bytes] 76  [32 zeros] 76 ...
```

The bytes are hexadecimal. A space is `00`. A newline is `76`, which the manual also lists as the Z80 instruction `HALT`.[^codes]

### The program counter walks the picture

The ROM takes the display file address and sets the high bit before jumping into a mirror of RAM. During an instruction fetch there, the display logic can take a character code and present `00`, a no-operation instruction, to the CPU. The CPU supplies successive addresses while the hardware builds the picture.[^video][^rom]

The distinction matters even for a letter. The code for an inverse A is `A6`. Read as ordinary machine code it would perform `AND (HL)`. Bit 6 is clear, so the display hardware substitutes a no-operation instruction. The newline has bit 6 set and gets through as a real `HALT`.[^codes][^gate]

The Z80 keeps running memory refresh cycles while halted. The low seven bits of the refresh register advance. Address line A6 connects to the interrupt input, so the progression of refresh addresses can wake the CPU. The ROM can now repeat the same row for the next strip of pixels, or move to the next row after eight passes.[^z80][^gate][^rom]

## Engineering reconstruction

### The CPU time that a short row cannot reclaim

Consider one scan line in the central text area. The ROM loads the refresh register with `DD`. Two more instruction fetches enable interrupts and jump to the row. In the cycle trace the first row fetch presents refresh byte `DF`. The sequence runs through `FF` and then `80`, where bit 6 is low. That gives 34 four-clock fetch cycles, including the one that presents `80`.[^timing]

| Stored characters in the row | Character fetches | First HALT | Further cycles while halted | Total fetch cycles |
|---:|---:|---:|---:|---:|
| 0 | 0 | 1 | 33 | 34 |
| 1 | 1 | 1 | 32 | 34 |
| 32 | 32 | 1 | 1 | 34 |

A full row uses 128 processor clocks for its 32 characters. The whole interval between consecutive row starts in the trace takes **207 clocks**. That includes the delimiter, time spent halted, interrupt entry and the instructions that prepare the following scan line. A short row trades character fetches for time in `HALT`. There is no branch back to BASIC in the gap.

### What a space actually buys

The ROM decides how to clear the screen by comparing the high byte of `RAMTOP` with `4D`. Since RAM starts at `4000`, the switch occurs at `0D00` bytes, exactly 3¼ KiB. The first address on the padded side is `4D00`. This also explains why the manual suggests changing the memory limit to influence `CLS`.[^vars][^rom]

On a short row, moving the print position to column 31 first materializes columns 0 through 30. Printing an ordinary space allocates the last byte. Nothing in that operation trims trailing blanks. Two histories can leave identical pictures and different amounts of room for variables.

## Experiment

The [model and optional ROM verifier](../../experiments/zx81-display-file/) start with an empty program and the normal two-row lower screen. They run the positioning and printing routines separately, so the intermediate size is visible. The verifier runs both archived ROM revisions.[^images]

| Operation in sequence | 1K display bytes | 16K display bytes |
|---|---:|---:|
| `CLS` | 25 | 793 |
| Repeat `CLS` | 25 | 793 |
| Position at row 0, column 31 | 56 | 793 |
| Print one space | 57 | 793 |
| Scroll once | 25 | 761 |
| After 22 scrolls in all | 25 | 89 |
| After 23 scrolls in all | 25 | 89 |
| `CLS` again | 25 | 793 |

Why stop at 89? The two lower rows retain 64 spaces. `SCROLL` removes the top row and inserts a short row immediately above those two. Once all 22 upper rows are short, scrolling replaces an empty row with another empty row.[^print][^rom]

Across all these states each central picture took 192 scan lines. All 191 intervals between their starts were 207 clocks. The 25-byte file spent 6,336 fetch cycles in the halted state after the delimiters. The 793-byte file spent just 192 there. The difference is exactly `768 × 8` character fetches.

### The most expensive clear started with fewer missing spaces

The 16K runs gave a second, less obvious result. The ROM can overwrite a stored space directly. At the end of a short row it instead opens a one-byte gap by moving everything behind it backwards through memory with `LDDR`.[^move]

| 16K clear | Spaces inserted | Bytes copied by that `LDDR` | CPU clocks in `CLS` |
|---|---:|---:|---:|
| First clear from 25 bytes | 768 | 12,672 | 1,815,589 |
| Repeat on 793 bytes | 0 | 0 | 289,957 |
| Rebuild from 89 bytes | 704 | 57,376 | 2,649,413 |

Follow the very first insertion. In the initial file the ROM moves 24 row terminators plus four bytes through the end of its working area. That is 28 bytes. After scrolling, it must also move the 64 spaces still sitting in the two lower rows. That makes 92 bytes. **Those 64 spaces travel again on every one of the 704 insertions.**

The [source map](../references/zx81-display-source-map.md) gives the sums and execution boundaries. A larger variable area would change the copy totals. These timings isolate ROM routines with display interrupts excluded during editing. They do not measure the wall time of a BASIC command on a television.

## What this teaches us

Sinclair offered two independent economies. Omitting the ends of rows made room for programs. Giving up the live picture in `FAST` made time for them. The distinction shows up most clearly on a blank television. Its appearance tells us very little about how much memory the screen occupies or how much work the next clear will take.

## Sources

[^fast]: Steven Vickers, Sinclair Research, *ZX81 BASIC Programming*, second edition, 1981, [chapter 13, p. 89](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=91).
[^margin]: Dave Curran, [“How the ZX81 Generates Video”](https://blog.tynemouthsoftware.co.uk/2023/10/how-the-zx81-generates-video.html), Tynemouth Software, October 2023, discussion of user code in the borders and the NMI generator.
[^video]: Wilf Rigter, [“ZX-81 Video Display System – Part 1”](https://www.timexsinclair.com/article/zx-81-video-display-system-part-1/index.html), *ZXir QLive Alive!*, vol. 6, no. 4, Winter 1996, pp. 20–21, especially the third task in the display sequence.
[^file]: Vickers, [chapter 27, pp. 171–172](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=173), particularly the [display file and short rows](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=174). See also [p. 151, RAM pack and listing behavior](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=153).
[^codes]: Vickers, character table, [space](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=183), [newline](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=186) and [inverse A](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=187).
[^gate]: David Ornstein, [“Perceptions”](https://timexsinclair.com/article/perceptions-5/index.html), *SYNC*, vol. 2, no. 2, March/April 1982, pp. 8–9, 12. See the discussion of M1, D6, A6 and newline. The article says the refresh register decrements. Zilog specifies incrementing, which agrees with the trace.
[^z80]: Zilog, [*Z80 CPU User Manual*, “Memory Refresh (R) Register”](https://www.zilog.com/docs/z80/um0080.pdf) and [`HALT` operation](https://www.zilog.com/docs/z80/um0080.pdf#page=195).
[^rom]: [*An Assembly Listing of the Operating System of the ZX81 ROM*](https://retroisle.com/sinclair/zx81/Technical/Firmware/ZX81-ROMdisassembly.php), revised October 23, 2003, preserved by Retro Isle. See `L0038`, `L0041`, `L0281`, `L08F5`, `L0A2A` and `L0C0E`. The [source map](../references/zx81-display-source-map.md) locates these in both images.
[^timing]: The [interrupt routine and display jump](https://github.com/proteanthread/ZX-81-ROMS/blob/b1901c18d5c7151b90ddc6c8f245b47eec68872d/src/zx81_roms.asm#L755-L806) supply the handler timings. The count of 34 includes the first delimiter fetch and the halted cycles in the pinned core.
[^vars]: Vickers, [chapter 28, pp. 177–178, `RAMTOP` and the display pointers](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=179).
[^print]: Vickers, [chapter 17, p. 115, `AT` coordinates and `SCROLL`](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=117) and [p. 178, `DF_SZ`](https://www.valoroso.it/file-share/documenti-manuali/Sinclair-ZX81-BASIC-programming.pdf#page=180).
[^images]: [Standard](https://github.com/proteanthread/ZX-81-ROMS/blob/b1901c18d5c7151b90ddc6c8f245b47eec68872d/zx81v1.rom) and [improved](https://github.com/proteanthread/ZX-81-ROMS/blob/b1901c18d5c7151b90ddc6c8f245b47eec68872d/zx81.rom) images in the ZX-81-ROMS archive. The verifier uses local files.
[^move]: [Character insertion](https://github.com/proteanthread/ZX-81-ROMS/blob/b1901c18d5c7151b90ddc6c8f245b47eec68872d/src/zx81_roms.asm#L2706-L2755) and [one-byte allocation and block move](https://github.com/proteanthread/ZX-81-ROMS/blob/b1901c18d5c7151b90ddc6c8f245b47eec68872d/src/zx81_roms.asm#L3166-L3188), checked against the instruction at `09AA`.
