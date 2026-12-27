# Eight queens in a floppy drive

Which square would you pick for a queen if you wanted the most ways to place the other seven?

The Commodore 1541 can work it out. In this experiment the computer sends a 140-byte program to the floppy drive. The drive tries every legal continuation, saves the first solution and counts how often each square appears in a finished board. The computer can ask for the whole report in 73 bytes.

![The first solution uses columns A E H F C G B D. The eight squares in the middle of the four edges each occur in 18 of the 92 solutions. Each corner occurs in four.](../../experiments/1541-queens/board.svg)

Pick D1 and there are 18 ways to finish. Move three squares in to D4 and there are only eight. The program that made these counts is new. The command that starts it appears in the drive manual, with one unfortunate punctuation mark.

## Historical record

### The missing colon on the demonstration disk

One of the files that [`LIST 4` misses](why-list-4-missed-five-commodore-files.md) on the 1541 demonstration disk is `DISK ADDR CHANGE`. Look inside it. At BASIC line 610 the program sends `"M-W"` to write into the drive's memory. In another file, `DISPLAY T&S`, line 410 uses `"M-R"` to read the byte at address `$0500`.[^disk]

In the corresponding command formats in Commodore's manual, all three strings have colons inside the quotes. The manual prints `"M-W:"` for writing, `"M-R:"` for reading and `"M-E:"` for executing a routine in the drive. Gerald Neufeld's 1984 guide warns readers about the syntax. His execute example uses `"M-E"` followed immediately by the bytes zero and five.[^manual][^guide]

Those two bytes give the low and high halves of an address. Here is what the memory command handler sees when we try the two spellings with the same arguments.[^mem]

| Command bytes in hexadecimal | Address bytes the drive takes | Destination |
|---|---|---|
| `4D 2D 45 00 05` | `00 05` | `$0500` |
| `4D 2D 45 3A 00 05` | `3A 00` | `$003A` |

The colon has become the low byte of the address. In both ROM trials below we stop the second case one instruction before the jump.

### Why that address?

The 1541 has a 6502, 2 KiB of RAM and 256 bytes per disk sector. Buffer 2 occupies `$0500–$05FF`. DOS already has work for much of the other RAM, including a disk job queue, a stack and the command buffer. The same processor takes care of files and runs the disk controller.[^drive]

Commodore even gave the beginning of buffer 2 a two-character name. The default destination of the user command `U3` is `$0500`. The next five commands lead to addresses three bytes apart, enough space at each for a jump instruction. The manual suggests installing such jumps to reach longer routines.[^user] We will spend the whole page on one job.

## Engineering reconstruction

The puzzle requires eight queens on an eight-by-eight board with no pair sharing a row, column or diagonal. In 1971 Niklaus Wirth used it to teach program development. His search extends a safe arrangement one column at a time. He describes both stopping at the first solution and carrying on until all 92 have appeared.[^wirth]

Turn that search sideways. Each row is one byte, with column A at the low bit. Put the first queen on A1. On the next row the same column is forbidden (`00000001`), one diagonal attacks B2 (`00000010`) and the other has gone off the board. The available squares are `11111100`. Try C2 first and save `11111000` for the day we have to come back.

That last step is cheap on a 6502. For a nonzero byte `p`, the expression `p AND (p − 1)` removes its lowest set bit. An exclusive OR with the old byte recovers just the chosen square. Shift the two diagonal masks in opposite directions as the search moves down a row. Bits that fall off either end have left the board.

The [assembly program](../../experiments/1541-queens/queens.s) keeps five bytes per row. Three record the attacks, one the untried squares and one the queen. The X register holds the row number. When a row runs out of choices, the program decrements X. The previous row still has its list of candidates. No recursive calls consume the drive's stack.

| Buffer 2 | Bytes | Contents |
|---|---:|---|
| `$0500–$058B` | 140 | Instructions |
| `$058C–$058E` | 3 | Unused |
| `$058F` | 1 | Solution count |
| `$0590–$0597` | 8 | First solution |
| `$0598–$05D7` | 64 | Completed boards containing each square |
| `$05D8–$05FF` | 40 | Search state |

Saving every solution in this format would cost `92 × 8 = 736` bytes. The question about the best square lets us discard each board after counting its eight queens. Every square's count fits in one byte. We give up the ability to tell which *pairs* of squares occurred together.

One small economy is hidden in the tally. To locate a queen the program shifts its row byte right until the one bit falls into the processor's carry flag. It loads the square's count, leaving carry alone, and executes `ADC #0`. Adding zero *with carry* increments the count. The bit that marked the queen has become the one we wanted to add.

## Experiment

The [experiment](../../experiments/1541-queens/) includes a portable model, a standalone 6502 run and a check using preserved 1541 and 1541-II ROMs. In each ROM we supply five `M-W` commands carrying 32, 32, 32, 32 and 12 bytes. Then we try two ways to start the same program without reloading it.[^trace]

| Command | First instruction | Where the program's `RTS` lands |
|---|---|---|
| `M-E` with address bytes `00 05` | `$0500` | `$EBFF` in the idle loop |
| `U3` | `$0500` | `$CB6F` in the user command handler |

Why two return addresses? The idle loop calls the command interpreter. The memory handler jumps straight to our code, so its return goes all the way back to that loop. The user handler makes an extra subroutine call to dispatch through its table. On return it still has to finish the command.[^dispatch]

The drive receives no help choosing moves. After each run, `M-R` gives the following first nine bytes, then the 64 counts in the figure. The ROM supplies a final carriage return after the data.

```text
5C  01 10 80 20 04 40 02 08
```

`$5C` is 92 in decimal. Each remaining byte has one bit set. Read them from left to right to get A1, E2, H3, F4, C5, G6, B7, D8.

### A check against a much larger computer

Wirth reports 15,720 individual square tests for his two Pascal programs on a CDC 6400. We can recover that number from the drive trace even though the 6502 considers a whole row of attacks at once.[^wirth]

| Queens placed | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Legal arrangements reached | 1 | 8 | 42 | 140 | 344 | 568 | 550 | 312 | 92 |

Every arrangement short of eight queens opens another row, including the empty board. That makes 1,965 rows. A complete scan of eight squares in each gives `1,965 × 8 = 15,720` tests.

Even the first solution agrees. By then the search has opened 113 rows. It exhausted 105 of them. The other eight took 1, 5, 8, 6, 3, 7, 2 and 4 tests, the one-based positions of the queens in the diagram. That gives `105 × 8 + 36 = 876`, exactly Wirth's figure. These are counts of candidate squares under a specified search order. They tell us nothing about relative processor speeds.

The verifier also compares every finished board in order with an independent search through all 40,320 column permutations. The [source map](../references/1541-queens-source-map.md) records the disk offsets and ROM entry points. Buffer 2 is assumed available. We simulate neither disk interrupts nor the serial bus. This establishes what the code computes in the supplied environment. Whether a particular drive can keep servicing other requests during the calculation remains untested.

## What this teaches us

On the demonstration disk, `DISPLAY T&S` asks the drive for a byte at `$0500`. In this experiment we ask the drive to treat the very same byte as an instruction. The distinction costs one letter in the command. The harder decision is what to bring back. Keeping a tally instead of a gallery of boards leaves room for the program, its working memory and the answer in a single sector buffer, with three bytes to spare.

The next experiment, [When the C64 waited for its drive](when-the-c64-waited-for-its-drive.md), gives half the board to the computer and follows both processors across the serial bus.

## Sources

[^disk]: [1540024-02 test/demo disk](https://www.zimmers.net/anonftp/pub/cbm/demodisks/drives/1541-demo.1540024-02.d64.gz), [directory entries and token locations](../references/1541-queens-source-map.md#two-basic-lines). The image contains examples of memory commands. The queens program was written for this experiment.
[^manual]: Commodore, *VIC-1541 Single Drive Floppy Disk User's Manual*, P/N 1540031-02, [pp. 38–39, memory commands](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=41).
[^guide]: Gerald Neufeld, *1541 User's Guide*, Datamost, 1984, [p. 96, warning about the colon](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=96) and [pp. 358–360, memory command formats](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=358).
[^mem]: Michael Steil's reconstructed DOS source, [address selection and indirect jump](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/memrw.s#L1-L22). The binary checks use the two images identified in the source map.
[^drive]: Commodore, [p. 5, specifications](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=8). Neufeld, [p. 100, buffer assignment](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=100) and [pp. 328–329, processor roles and memory map](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=328).
[^user]: Commodore, [p. 39, user commands](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=42). Compare the [default table](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/vector.s#L159-L171).
[^wirth]: Niklaus Wirth, “Program Development by Stepwise Refinement,” *Communications of the ACM* 14(4), April 1971, pp. 221–227. See [pp. 222–223 on partial solutions](https://john.cs.olemiss.edu/~hcc/csci658/notes/localcopy/WirthStepwiseRefinement.pdf#page=2) and [p. 226 on the full search and its measured counts](https://john.cs.olemiss.edu/~hcc/csci658/notes/localcopy/WirthStepwiseRefinement.pdf#page=6).
[^trace]: [Verifier and assembly instructions](../../experiments/1541-queens/README.md), [trace boundaries](../references/1541-queens-source-map.md#command-execution).
[^dispatch]: [Idle loop](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/idle...sf.s#L9-L16), [command dispatch](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/parsex.s#L14-L36) and [user dispatch](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/block.s#L1-L23).
