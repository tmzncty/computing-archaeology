# Can a glider cross a serial cable?

Watch the colors. The C64 calculates the cyan cells. Four 1541 disk drives calculate the green, yellow, red and purple cells, in that order. Each change of color marks a boundary between two processors.

![Mirrored diamonds evolve across five colored strips on the C64 display](../../experiments/1541-life/diamonds.gif)

*64 generations of Conway's Life, captured in VICE and played back faster. [Run the program](../../experiments/1541-life/).*

When these machines [drew the Mandelbrot set](painting-mandelbrot-with-four-1541s.md), the C64 could leave the drives alone until the picture was almost finished. Here a decision by drive 8 can depend on three cells that the C64 calculated a moment ago. How often do they have to talk to one another? And can five processors still beat one?

## Historical record

In October 1970 Martin Gardner introduced readers of *Scientific American* to John Conway's Life. A live cell survives if two or three of its eight neighbors are alive. A dead cell comes to life if exactly three are alive. Births and deaths happen simultaneously. A cell born this turn cannot help a neighbor survive the same turn.[^gardner]

The choice of neighbors got interesting on a real computer. In September 1978 Commodore published “Life for Your PET” in *The Transactor*. The author describes a BASIC version that took about two and a half minutes for one generation on the PET's 40 × 25 display. The bulletin reports two generations per second for a machine-language version.[^pet] Those are period reports about the PET.

The 6502 routine used a copy of the screen called `RCS` and built the next generation in `TEMP`. To find the cell to the right, it could add one to an address. At the end of a row that reached the leftmost cell **one line lower**. The author called the resulting geometry a “helix”.[^helix]

Our new program uses the same screen dimensions with different edges. The right neighbor of column 39 is column 0 of the same row. Row 24 touches row 0. That puts the C64 and drive 11 next to each other across the ends of the screen.

## Engineering reconstruction

### A birth on another machine

Gardner showed a five-cell pattern called a glider. After four generations its original shape reappears one column to the right and one row down.[^glider] Put one at the bottom of the C64's strip. Here are columns 2 through 4, counting both coordinates from zero.

```text
              Generation 0       Generation 1
C64     y=2       .#.                ...
        y=3       ..#                #.#
        y=4       ###                .##
        ------------------------------------
Drive 8 y=5       ...                .#.
```

The first cell born on drive 8 is at (3, 5). All three parents are on the C64. If drive 8 sees the C64's newly calculated row 4, it counts only two parents. It has to see **yesterday's row**.

The other four gliders start at the same place relative to their own boundaries. Watch the purple one reappear at the top in cyan.

| Exchange the old rows | Treat the adjoining rows as empty |
|---|---|
| ![Five gliders cross processor boundaries and change color](../../experiments/1541-life/gliders.gif) | ![Five gliders collapse into five stationary blocks](../../experiments/1541-life/cut.gif) |

In the right-hand run the data still travel down the cable. We deliberately replace the two outside rows of each strip with zeros before counting neighbors. Five births disappear on the first turn. By generation three all five gliders have become stationary two-by-two blocks. Both runs use the same rules inside a strip.[^trace]

### Give each drive a memory of its own

The board takes 125 bytes at one bit per cell. A processor owns five rows, or 25 bytes. To update them it needs a copy of the row immediately above and the row immediately below. The extra rows include the diagonal neighbors.

At the start the C64 broadcasts the entire board. Each drive selects its five rows and keeps them between calls. For subsequent generations the C64 can get away with broadcasting two packets.

| Packet | For drive 8 | For drive 9 | For drive 10 | For drive 11 |
|---|---:|---:|---:|---:|
| Old row above | 4 | 9 | 14 | 19 |
| Old row below | 10 | 15 | 20 | 0 |

Each packet holds four rows of five bytes. All drives receive all 40 bytes. Each uses ten. The C64 already has its neighbors, rows 24 and 5, from the preceding picture.

### Ask once, collect four replies

The C64 gives the drives one listen address while leaving each drive's talk address alone. A single `U3` starts all four copies of the program. The C64 then calculates its own strip.[^addresses]

Here the [serial bus](how-two-1541s-heard-one-command.md) gives us another saving. The C64 sends **one** memory-read command to the common listener. Each drive prepares 25 bytes starting at its own `$0389`. The C64 invites drives 8, 9, 10 and 11 to talk in turn. The other three keep their replies until addressed.[^talk]

The C64 puts the four replies and its own strip in a second board. Only when all five strips are present can it replace the old board and begin the next generation. The PET's distinction between `RCS` and `TEMP` now extends across five machines.

## Experiment

### Does sending fewer rows pay?

We ran the mirrored diamonds for 64 generations three ways. The solo C64 updates all five strips in sequence. Both four-drive builds return all 100 remote bytes each generation so the C64 can show the entire board. We changed how much state the C64 sends back to the drives.[^trace]

| Program | Board bytes sent to drives over 64 turns | Total PAL C64 cycles |
|---|---:|---:|
| C64 alone | 0 | 12,440,441 |
| Send the whole board every turn | 8,000 | 37,679,492 |
| Send the seed, then just the edges | 2,645 | 27,941,716 |

The middle column counts each broadcast payload once. The timing includes startup, uploading the drive code, bus commands, computation, replies, drawing and sending the final command to restore the individual addresses.

Remembering the strips saved **25.8%** of the four-drive time. The resulting program still took **2.25 times as long** as the C64 alone. We checked the screen and packed board at every generation against an independent coordinate model. All three runs agreed.

### Where the time went

| C64 activity over 64 generations | Cycles with edge exchange |
|---|---:|
| Set up, draw the seed and install the workers | 537,013 |
| Prepare and send inputs, start the drives | 6,144,015 |
| Compute the C64's own strips | 1,987,795 |
| Request, wait for and collect remote strips | 16,897,210 |
| Replace and display the board, advance the turn | 2,366,065 |
| Send the address restoration command | 9,618 |

Collecting the answers alone took more time than the entire solo run. Even if the C64 could calculate its own strip instantly, there would still be four talkers taking turns on one wire.

## What this teaches us

The glider never travels down the cable. The C64 sends five bytes describing row 4. A processor in a disk drive finds three live neighbors and creates a cell in row 5. Four generations later we recognize the shape again.

The same machinery that sped up a fractal slowed down Life. Each fractal pixel could absorb many multiplications before the computer needed to hear from a drive. Here a handful of additions per cell leads straight to another round of communication. Showing every generation makes the return trip unavoidable in this design.

These measurements cover one PAL configuration in VICE. They leave physical bus timing, other update algorithms and programs that display fewer generations open.

## Sources

[^gardner]: Martin Gardner, “Mathematical Games,” [*Scientific American*, October 1970, pp. 120–121](https://www.wkbpic.com/wkbx/SA/1970/1970-10-01.pdf#page=122), rules and simultaneous updates.
[^pet]: Commodore Business Machines, “Life for Your PET,” [*The Transactor*, bulletin 5, September 30, 1978, scan pp. 25–26](https://www.commodore.ca/wp-content/uploads/2015/12/the_transactor_vol01_05_1978-sep-30-www.commodore.ca_.pdf#page=25). See the editorial introduction and the programmer's recollection of the BASIC version.
[^helix]: [“Life for Your PET,” scan pp. 27–28](https://www.commodore.ca/wp-content/uploads/2015/12/the_transactor_vol01_05_1978-sep-30-www.commodore.ca_.pdf#page=27), `RCS`, `TEMP` and the edge behavior of `NBRS`.
[^glider]: Gardner, [pp. 122–123, especially the five positions of “The glider”](https://www.wkbpic.com/wkbx/SA/1970/1970-10-01.pdf#page=124).
[^addresses]: [Power-up addresses](../references/1541-four-source-map.md#why-four-drives) and the drive ROM's [user-command dispatch](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/block.s#L1-L23) and [vectors](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/vector.s#L64-L76).
[^talk]: DOS 325302-01 + 901229-05, [address selection](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ser.atn.s#L45-L73), [talker dispatch](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ser.atn.s#L99-L127) and [consuming the selected reply](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ser.talk.s#L58-L90).
[^trace]: [Program and reproduction instructions](../../experiments/1541-life/), [captured timings](../../experiments/1541-life/trials.csv) and [source map and measurement boundaries](../references/1541-life-source-map.md).
