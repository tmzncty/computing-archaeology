# Following a birth across two processors

[Article](../io/can-a-glider-cross-a-serial-cable.md) · [Experiment](../../experiments/1541-life/) · [Timings and final hashes](../../experiments/1541-life/trials.csv)

## Which cells count as neighbors?

In 1978 a PET programmer gave Life a twist by adding one to an address. In “Life for Your PET,” *The Transactor*, bulletin 5 (30 September 1978), the 6502 routine `NBRS` takes the next byte as the neighbor to the right. On an interior row of the 40-column display, the right neighbor of column 39 is therefore column 0 **one row lower**. The author calls the shape a “helix” and warns that a spreading pattern can meet itself. The same program reads one generation from `RCS` and writes the next to `TEMP`. See [scan pp. 27–28](https://www.commodore.ca/wp-content/uploads/2015/12/the_transactor_vol01_05_1978-sep-30-www.commodore.ca_.pdf#page=27).

Martin Gardner’s [October 1970 *Scientific American* column, pp. 120–121](https://www.wkbpic.com/wkbx/SA/1970/1970-10-01.pdf#page=122), gives John Conway’s rules. Count all eight neighbors, including diagonals. Three live neighbors bring an empty cell to life. Two or three keep a live cell alive. All other cells end up dead. Every count uses the same generation. So a cell beside a partition needs the neighboring processor’s old edge, even if that processor has finished its next generation.

Gardner’s [glider, pp. 122–123](https://www.wkbpic.com/wkbx/SA/1970/1970-10-01.pdf#page=124), makes a useful test. In empty space the five cells `.#./..#/###` reappear one column right and one row down every four generations. Place that trajectory across a processor boundary and check the coordinates. Counting five cells alone would also accept a stationary pattern.

## Drawing one cell

The *Commodore 64 Programmer’s Reference Guide*, [pp. 376–377](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-07-appendices.pdf#page=4), gives space as screen code `$20`. Adding `$80` selects its reverse, a solid `$A0` block. For zero-based position `(x,y)`, add `40*y+x` to `$0400` for the character and to `$D800` for its foreground color. See [pp. 382–383](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-07-appendices.pdf#page=10) for both default maps and all 16 colors.

The [program](../../experiments/1541-life/life.s) gives the five strips color indices 3, 13, 7, 10 and 4. The same color scheme is used for the solo control so the screen can be compared directly.

## One generation in memory

The top five rows belong to the C64. The next four groups of five belong to drives 8, 9, 10 and 11 respectively. Each row takes five bytes with the leftmost cell in the high bit. The C64 retains the current board at `$C105–$C181`, with five bytes on either side for wraparound, and collects the new board at `$C200–$C27C`.

| Drive address | Use |
|---|---|
| `$0300–$037C` | The seed or a complete board in the full-board control. Copy row 0 to `$037D–$0381` for drive 11's lower neighbor. |
| `$0300–$0327` | On later turns of the edge protocol, four rows from above and four from below replace the start of the input buffer. |
| `$0384–$03A6` | Five bytes above, 25 bytes of local cells, five bytes below. The middle bytes persist from one call to the next. |
| `$03B0–$03B2` | Temporary shift register and counters. |
| `$03C0–$04E5` | Seven rows of 42 bytes, including copies of the last and first column at opposite ends. |
| `$0500–$05F6` | The 247-byte edge worker, including its turn counter and tables. `U3` enters at `$0500`, `U4` at `$0503`. |

The [same update routine](../../experiments/1541-life/step.inc) runs on both kinds of machine. It expands all 35 input bytes before changing a single packed cell. X indexes the northwest neighbor. The eight additions and loads use offsets 0, 1, 2, 42, 44, 84, 85 and 86. Offset 43 supplies the old center bit when the total is two. Eight rotations replace one byte of the packed strip. At the end the two outside rows still belong to the **old** generation. The verifier checks them separately from the new middle.

## Why the four replies survive

The [shared uploader](../../experiments/1541-pair/broadcast.inc) changes only the LISTEN bytes at `$77`. On these [ROMs](1541-pair-source-map.md#machines-and-programs) the [attention handler](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ser.atn.s#L45-L73) distinguishes `$48–$4B` at `$78` while all four drives listen to `$28`. The worker uses the bottom two bits of `$78` as its table index. It keeps the common listener throughout the simulation.

1. For the seed, send five `M-W` commands of 25 data bytes each to unit 8. For an edge update, send two of 20 bytes each, at `$0300` and `$0314`. Then send `U3` and compute the local strip.
2. Send `4D 2D 52 89 03 19` on channel 15 to unit 8. Each [memory-read handler](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/memrw.s#L23-L45) prepares a 25-byte reply from `$0389`. The C64 addresses each TALK number in turn and selects secondary address `$6F`. It checks zero KERNAL status for each payload byte, a trailing carriage return and final status `$40` after untalk.
3. A device hearing someone else's TALK [waits for the release of attention](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ser.atn.s#L99-L127). Only the [selected talker](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ser.talk.s#L58-L90) consumes its pending data. Collect all four replies before sending another DOS command. The [command parser](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/parsex.s#L1-L8) calls `okerr` and the [status path](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/erproc.s#L263-L301) can replace channel state.
4. After the last turn broadcast `U4`. The [command table](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/vector.s#L64-L76) lets the worker put a short restoration routine three bytes after the first entry. Each drive derives its own LISTEN byte from TALK by XOR with `$60`. The C64 checks for serial errors during the run. The monitor checks the restored address pairs after the final raster wait.

## What the cycles include

The [verifier](../../experiments/1541-life/verify/trace.py) uses Debian cc65 2.19 and VICE 3.9 with the [pinned ROMs](1541-team-source-map.md#inputs), [PAL C64C startup](1541-team-source-map.md#start-state) and [same drive settings](1541-mandelbrot-source-map.md#timing-and-evidence) as the fractal experiment. The default PRG is 1,301 bytes including its load address, SHA-256 `3163cf14c50692b726d13c1f14fd98fd8719e76a521ca394d1866b8568324c08`.

All boundaries are C64 execution breakpoints. The CSV sums the repeated intervals across the specified number of turns.

| Field | Boundaries |
|---|---|
| `setup` | `main` to first `round`, including seed display and any alias changes and code installation. |
| `dispatch` | `round` to `local`, including wraparound, input preparation, transmission and `U3`. Zero for solo. |
| `local` | `local` to `join` for the host strip. For solo, `round` to `commit` includes preparation and all five strips. |
| `collect` | `join` to `commit`, including the shared request, any waiting and storage of all four replies. Zero for solo. |
| `display` | `commit` to next `round` or `finish`, including board replacement, drawing and loop control. |
| `cleanup` | `finish` to `done`, sending `U4` on a drive build. Zero for solo. |
| `total` | `main` to `done`. Excludes boot, the final raster wait and waiting for space. |

At each `commit` the monitor saves the old board, the new board and the old screen. For each active drive it also saves both addresses, the command buffer prefix and the 35-byte strip. The [coordinate model](../../experiments/1541-life/life.py) supplies expected bytes. At `ready` check the final board, screen, colors and addresses. A second cold boot per build keeps only `main`, `done` and `ready` and must match their timestamps and the final result. The last column hashes 125 packed board bytes.
