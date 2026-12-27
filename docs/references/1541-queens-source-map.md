# Following a 1541 command into buffer 2

[Article](../io/eight-queens-in-a-1541.md) · [Reproduction instructions](../../experiments/1541-queens/)

## Two BASIC lines

Use the decompressed 1540024-02 disk from the [directory study's input table](1541-directory-source-map.md#inputs). The table gives the archive link and SHA-256 digest. The disk is evidence for the command spelling and address. The verifier runs without a disk image.

Directory slots below count from zero. Follow each file's track and sector links, skipping two link bytes per sector. All the file sectors needed here are on tracks with 21 sectors. Their image offsets are `256 × (21 × (track − 1) + sector)`. The offsets in the last column point at the M inside the quoted command.

| File | Directory track, sector, slot | File sectors through the example | Line | Image offset |
|---|---|---|---:|---|
| DISK ADDR CHANGE | 18, 1, 7 | 16/0 → 16/10 → 16/20 → 16/8 | 610 | `$143B2` |
| DISPLAY T&S | 18, 4, 3 | 16/15 → 16/18 → 15/6 → 15/16 → 15/4 | 410 | `$12AD1` |

Start nine bytes before each offset. Skip the two-byte BASIC link and read the line number low byte first (`62 02` or `9A 01`). The next bytes are the `PRINT#` token, `15,` and the opening quote. At the two offsets, find `4D 2D 57 22` and `4D 2D 52 22` respectively. The fourth byte is the closing quote. In the second program, the two `CHR$` arguments that follow are 0 and 5. Neither example executes the queens program.

## Command execution

The [verifier](../../experiments/1541-queens/verify/trace.py) reuses the [directory verifier's](../../experiments/1541-directory/verify/trace.py) SHA-256 checks for the 325302-01 + 901229-05 and 251968-03 binaries. Map each at `$C000–$FFFF` in a separate py65 CPU. Source labels below come from the [reconstructed 1541-II tree](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/README.md). Both archived binaries reach the addresses used here.

Start with zeroed RAM except for the following setup. Fill buffer 2 with `$A5` so a search that relies on cleared counters will be visible. Set the stack pointer to `$B9`. Set `$023A–$023D` to `84 05 FF FF`, `$AB–$AC` to `05 06`, `$0256` to `0F` and `$A4` to `02`. This supplies [selected channel mappings](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/dskint.sf.s#L197-L234) and the high byte of the command buffer pointer. Call `USRINT` at `$CB63` to install the default user table.

For each command, deposit the exact bytes at `$0200` without an extra carriage return, set `$A3` to the length and set `$83` and `$84` to 15. Enter the [idle loop's subroutine call](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/idle...sf.s#L10-L16) at `$EBFC`. Stop on return to `$EBFF` and check the stack pointer. The [interpreter](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/parsex.s#L1-L36) sets up the command and jumps through its dispatch table.

| Step | Observations |
|---|---|
| Upload | [`M-W`](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/memrw.s#L48-L54) at `$CB50` copies data from `$0206` onward. Use offsets `$00`, `$20`, `$40`, `$60` and `$80` within page 5. Compare the assembled bytes with RAM after all five transfers. |
| First launch | `4D 2D 45 00 05` reaches [`MEM`](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/memrw.s#L1-L22) at `$CAF8`. It loads `$6F–$70` from `$0203–$0204`. At `$CB1D`, `JMP ($006F)` enters `$0500`. |
| Second launch | `55 33` enters [`USER`](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/block.s#L1-L23) at `$CB5C`. `JSR USREXC` leaves a second return address on the stack. Byte offset 4 in the [table at `$FFEA`](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/vector.s#L159-L171) gives the word at `$FFEE`. The program returns to `$CB6F`, which jumps to `ENDCMD`. |
| Read after each launch | `4D 2D 52 8F 05 49` requests 73 bytes at `$058F`. [`MEMRD`](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/memrw.s#L23-L45) stages the first byte at `$0243` via `GE20`. Select internal channel 5 at `$82` and call [`GETERC`](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/tst4.s#L80-L112) at `$D414` for successive bytes until `$F7` becomes `$80`. The last byte is `$0D`. |
| Extra colon | Supply `4D 2D 45 3A 00 05`. Stop **before** `$CB1D` and inspect `$6F–$70`. The word is `$003A`. |

Commodore gives 34 as the maximum write size on [p. 38](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=41). Neufeld gives 32 on [p. 359](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=359). The experiment stays within both figures and leaves the maximum unresolved.

## Checking the search

The [linker configuration](../../experiments/1541-queens/verify/drive.cfg) places the routine in one page. The assembler checks that the last instruction precedes the result. The verifier reads exported labels from the linker. At `placed` it records rows zero through X at `board`. At `found` it copies all eight bytes. These observations take place outside the simulated memory and never supply choices to the drive. The reply is checked separately through the ROM's output path.

Wirth reports 876 square tests to the first solution, at least eight between successive solutions and 15,720 in all on [p. 223](https://john.cs.olemiss.edu/~hcc/csci658/notes/localcopy/WirthStepwiseRefinement.pdf#page=3) and [p. 226](https://john.cs.olemiss.edu/~hcc/csci658/notes/localcopy/WirthStepwiseRefinement.pdf#page=6). At each completed board, count one row opened by the empty board and one by each earlier nonempty partial board. Eight rows are on the current path. Each other row has tried eight squares. Add the one-based column positions on the current path to recover the cumulative trial count. The [unit tests](../../tests/test_1541_queens.py) compare the first, minimum and maximum intervals and count the final backtracking through exhaustion.

The harness supplies the effect of receiving commands and taking bytes from the talk channel. It skips reset, direct-access buffer allocation, interrupts, peripheral behavior and bus handshaking. The standalone run bypasses DOS entirely, with a synthetic return to `$8000`. Only the two firmware runs exercise command dispatch.
