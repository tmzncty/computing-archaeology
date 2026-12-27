# Painting the Mandelbrot set with four 1541s

The picture looks broken for most of the run. Thin blue stripes appear on a black screen. Then the gaps close in four passes, one for each disk drive.

![The C64 draws interleaved lines from the middle out. Four sets of incoming lines fill the gaps.](../../experiments/1541-mandelbrot/progress.gif)

*Playback of 19 VICE screenshots, with the pauses shortened and the finished frame held. [Still image](../../experiments/1541-mandelbrot/mandel.png) · [Run the program](../../experiments/1541-mandelbrot/)*

In the [previous experiment](could-a-c64-keep-four-drives-busy.md), the four drives found 6,282 ways to place eight queens. Eight bytes carried the entire answer back. This time they have to send **1,600 bytes of pixels** through the same cable. Is it still worth asking them to help?

## Historical record

Kurt Zimmermann gave readers of *64’er* a way to follow a Mandelbrot calculation in October 1991. His program needed a 1541 at device 8 because the drive computed half the picture. A flash of the red LED meant the drive was sending a line of the image to the computer.[^zimmermann]

In July 1993, Peter Klein described a choice Matthias Weber had made in his winning entry in the magazine's fractal competition. Weber's program used the drive processor in parallel only when the work justified the time spent transferring data on the serial bus.[^klein]

Both reports describe a single drive doing arithmetic. The four-drive program below is a new experiment. We can give every machine the same calculation and change just how often the C64 asks for its pixels.

## Engineering reconstruction

### Keep the middle of the picture for the C64

Choose a point `c` in the complex plane. Starting at zero, repeatedly square the current value and add `c`. A point that escapes quickly costs a few multiplications. Near the boundary we can spend our entire allowance of 24 iterations on a single pixel.

Dividing the screen into five horizontal bands would leave one machine with much of the dense middle. Instead, number the rows outwards from the real axis. The C64 takes rows 0, 5, 10 and so on. Drive 8 takes 1, 6, 11. Drive 11 takes 4, 9, 14. Each machine gets a turn near the middle and another near the edge.

The upper and lower halves are mirror images. Changing the sign of the imaginary coordinate reverses the sign of the imaginary result at every step, leaving the squared distance unchanged. We can compute 50 rows of 160 points, reflect them to get 100 rows and double each row vertically for the VIC-II's 160 × 200 multicolor bitmap.[^graphics]

That gives each processor 1,600 points. Four two-bit colors fit in one byte, so a machine's entire contribution fits in 400 bytes.

### Five rows fit neatly on a page

The idle 1541 gives us four 256-byte data buffers before we reach the buffer reserved for the disk's block availability map.[^buffers] Here is how we use them.

| Drive RAM | Contents |
|---|---|
| `$0300–$03C7` | First five rows, 200 bytes |
| `$0400–$04C7` | Last five rows, 200 bytes |
| `$0500–$06D2` | Program, 467 bytes |
| `$06E0–$06F8` | Arithmetic, packing and progress, 25 bytes |

Why leave 56 bytes unused after the first five rows? The drive's `M-R` command uses the low byte of a pointer to track the end of a reply. In this ROM the pointer can wrap without advancing to the next page.[^read] Put the sixth row immediately after the fifth and the seventh row would start at offset 240. Its first 16 bytes would fit. The remaining 24 would be on the other side of the boundary.

The gap lets us collect each drive's picture with two identical requests apart from the page number. It also lets us run a control with ten separate requests for one row each.

### The last 19 bytes

As in the [four-drive search](could-a-c64-keep-four-drives-busy.md#let-each-drive-find-its-own-jobs), drives 8 through 11 temporarily share a listen address. The C64 sends the worker program once, in fourteen 32-byte writes and a final write of 19 bytes. It then sends `U3` to start all four copies. Each drive restores its own listen address and uses its device number to pick its rows.[^bus]

At the C64 instruction just before starting the `U3` transaction, our first check of the uploaded program failed. All four copies agreed with the assembler for the first 448 bytes. All four ended in 19 zeros.

The C64 had finished sending the last write. The drive DOS still had work to do. When the C64 reached its own drawing routine after sending `U3`, all 467 bytes matched on all four drives. The [verifier](../../experiments/1541-mandelbrot/verify/trace.py) now checks both moments. The exact contents at the earlier stop depend on the starting state and timing of this run.

## Experiment

### How much of the picture is hiding in the drives?

We stopped the C64 after each of its ten rows and inspected all five row counters through the VICE monitor. The program itself waits until the end of the local calculation before making the first read.[^trace]

| C64 rows drawn | Drive 8 | Drive 9 | Drive 10 | Drive 11 |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 1 |
| 3 | 3 | 3 | 3 | 3 |
| 5 | 5 | 6 | 6 | 7 |
| 6 | 7 | 8 | 9 | 10 |
| 8 | 10 | 10 | 10 | 10 |

By the eighth stop **48 of the 50 rows were complete**. Only eight had reached the screen. All four drives were already waiting with their pictures in RAM.

### What does a trip down the cable cost?

The solo build gives the C64 all five sets of rows. The two four-drive builds use the same worker code and the same memory layout. We timed from entry through the last row, including display setup, uploading, arithmetic, replies and plotting. Waiting for the display to refresh and for the user to press space comes afterwards.[^trace]

| Build | Requests for pixels | PAL C64 cycles | Speedup |
|---|---:|---:|---:|
| C64 alone | 0 | 85,153,311 | 1.00× |
| Four drives, one row per read | 40 | 23,621,173 | 3.60× |
| Four drives, five rows per read | 8 | 22,809,430 | 3.73× |

Both four-drive runs reached the first read at the same cycle. From there to the end, the one-row version took 4,409,764 cycles and the five-row version took 3,598,021. The same 1,600 bytes travelled in both cases. Removing 32 transactions saved 811,743 cycles, about 18% of the time spent collecting and plotting the remote rows.

### How faithful is the outline?

All three builds produced the same 8,000 bitmap bytes as an independent [Python calculation](../../experiments/1541-mandelbrot/mandel.py). The verifier also checked the 400 bytes on each processor and every reply in the C64's receive buffer.[^trace]

The machines store coordinates in units of 1/256. At the twelfth pixel of the innermost row, `c = (−497 + 3i)/256`, the fixed-point calculation escapes on step 7. A floating-point calculation escapes on step 5. Our palette puts those on opposite sides of the light blue to cyan threshold.

Across the 8,000 computed points, changing the arithmetic changed 539 escape results and 131 colors. Black means the point survived our 24 tests. Membership in the Mandelbrot set requires a bounded orbit forever.

## What this teaches us

The black stripes in the opening picture tell us something the final bitmap cannot. A drive can finish its work long before anyone sees it. The arithmetic runs on five processors at once. The C64 still has to give each drive a turn on the wire.

For this view, with these emulated machines, sending a picture paid off. Zooming to a different region, changing the iteration limit or asking for more colors would change the balance. We have yet to measure it on a physical chain of drives.

[What if every drive needs its neighbors’ results before it can go on?](can-a-glider-cross-a-serial-cable.md)

## Sources

[^zimmermann]: Kurt Zimmermann, [“3D Chaos,” *64’er*, October 1991, p. 28](https://kekse.biz/home/zines/64er/64er_1991_10.pdf#page=28) and [p. 33, “Weitere Tips,” item 6](https://kekse.biz/home/zines/64er/64er_1991_10.pdf#page=33).
[^klein]: Peter Klein, [“Fraktal-Rekord,” *64’er*, July 1993, p. 77](https://kekse.biz/home/zines/64er/64er_1993_07.pdf#page=77), paragraph beginning “Transputer”.
[^graphics]: Commodore, [*Commodore 64 Programmer's Reference Guide*, pp. 125–128](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-03-programming_graphics.pdf#page=27), bitmap addressing and multicolor mode.
[^buffers]: Gerald Neufeld, [*1541 User's Guide*, Datamost, 1984, p. 329](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=329), drive memory map.
[^read]: DOS 325302-01 + 901229-05, [`memrd`](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/memrw.s#L23-L45), [`getbyt`](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/tst2.s#L433-L448) and [`geterc`](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/tst4.s#L80-L112).
[^bus]: [Device numbers and upload protocol](../references/1541-four-source-map.md), [`M-W` loop](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/memrw.s#L48-L54) and [Commodore's drive manual, p. 39, `U3`](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=42).
[^trace]: [Measurement details](../references/1541-mandelbrot-source-map.md), [observations](../../experiments/1541-mandelbrot/trials.csv) and [reproduction instructions](../../experiments/1541-mandelbrot/).
