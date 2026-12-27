# Following a scanline from the 1541 to the VIC-II

[Article](../io/painting-mandelbrot-with-four-1541s.md) · [Program](../../experiments/1541-mandelbrot/) · [Measurements](../../experiments/1541-mandelbrot/trials.csv)

## What the red LED meant

In October 1991, Kurt Zimmermann gave readers of *64’er* a way to watch a Mandelbrot calculation. His program required a 1541 at device 8 because it computed half the image. When its red LED flashed, the drive was sending one screen line of data to the computer. See “3D Chaos,” [p. 28](https://kekse.biz/home/zines/64er/64er_1991_10.pdf#page=28) and [p. 33, “Weitere Tips,” item 6](https://kekse.biz/home/zines/64er/64er_1991_10.pdf#page=33).

Two years later, Peter Klein described a different bargain. Matthias Weber’s contest winner used the 1541 in parallel only when the work justified the cost of transferring data over the serial bus. See [“Fraktal-Rekord,” *64’er*, July 1993, p. 77, “Transputer”](https://kekse.biz/home/zines/64er/64er_1993_07.pdf#page=77). Both accounts describe one drive doing arithmetic. The four-drive experiment here is an independent design.

## How a line reaches the VIC-II

Commodore’s *Commodore 64 Programmer’s Reference Guide* locates the screen at `$0400` and color RAM at `$D800` in the default layout ([pp. 101–103](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-03-programming_graphics.pdf#page=3)). Its [bitmap example, pp. 122–123](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-03-programming_graphics.pdf#page=24) puts the bitmap at `$2000`. Set bit 5 of `$D011` and bit 4 of `$D016` for multicolor bitmap mode. Each byte holds four pixels. The pairs `00`, `01`, `10` and `11` select background 0, the high and low screen nibbles, and color RAM respectively ([pp. 127–128](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-03-programming_graphics.pdf#page=29)).

A 160-pixel row packs into 40 bytes. The VIC-II stores the eight rows of a cell together ([pp. 125–126](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-03-programming_graphics.pdf#page=27)). For this 160 × 100 image, byte `j` of row `r` goes to `$2000 + 320*(r div 4) + 8*j + 2*(r mod 4)` and the following address. Writing each byte twice fills 200 scanlines. The first four pixels land at `$2000` and `$2001`, the next four at `$2008` and `$2009`.

The [host code](../../experiments/1541-mandelbrot/mandel.s) uses `$D018 = $18` in the initial VIC bank. Screen bytes are `$6E`, the low nibble of color RAM is 3 and the background is 0. That gives black, blue, light blue and cyan. Black also fills rows before their data arrive.

## Reproducing the arithmetic

The [ca65 routine](../../experiments/1541-mandelbrot/render.inc) is assembled twice. The C64 build calls the plotter on completing each row. The 1541 build leaves its pixels in RAM. The usual iteration `z ← z² + c` starts at zero. The first value we test is `z = c` at step 1.

- For column i in 0 through 159 and distance j in 0 through 49, use `a = −552 + 5i` and `b = 3 + 6j`. All components are signed integers in units of 1/256. The two central rows straddle the real axis.
- Escape if either absolute component reaches 512. Otherwise compute `u = floor(x²/256)` and `v = floor(y²/256)`. Escape if `u + v ≥ 1024`. This convention includes equality at the cutoff.
- Form the next pair simultaneously as `(u − v + a, 2 trunc(xy/256) + b)`. The multiplier shifts in eight bits and handles the ninth separately. Restoring the sign after truncating the magnitude gives the same escape test under reflection.
- Steps 1–3 give index 1, 4–6 give 2 and 7–24 give 3. Points still present after step 24 give 0. The [model](../../experiments/1541-mandelbrot/mandel.py) compares these integer results with Python floating point using the same coordinates, radius rule and limit.

## Drive memory and transfer

Neufeld's [p. 329 memory map](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=329) labels `$0300–$06FF` as data buffers 0 to 3. The code uses those four pages on each idle drive and leaves buffer 4 alone. For the shared address and `U3` mechanism see the [previous trace](1541-four-source-map.md#what-crossed-the-bus) and [ROM identification](1541-pair-source-map.md#machines-and-programs).

At `$0500` each drive reconstructs its LISTEN byte by XORing its TALK byte at `$78` with `$60`, writes it to `$77` and adds one to the bottom two bits to get a worker number. Worker w processes `j = w + 5k` for k from 0 to 9. On the C64 the two output pages start at `$C000` and `$C100`. The C64 later reuses `$C000` for replies after plotting its own rows.

The first five-row request on channel 15 is `4D 2D 52 00 03 C8`. The second changes `03` to `04`. The one-row control sends `28` as length and uses offsets `00`, `28`, `50`, `78` and `A0` in each page. All numbers in these commands are hexadecimal. [MEMRD](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/memrw.s#L23-L45) keeps the final offset in one byte. [GETBYT](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/tst2.s#L433-L448) increments the low pointer byte. [GETERC](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/tst4.s#L80-L112) provides the trailing carriage return. The C64 checks zero KERNAL status during the payload and `$40` with the final `$0D`.

## Timing and evidence

Use the [pinned inputs](1541-team-source-map.md#inputs) and [PAL C64C startup procedure](1541-team-source-map.md#start-state). The default PRG built with Debian cc65 2.19 is 1,866 bytes including the load address, SHA-256 `c6917f38d9cdc3382873895df2083dfbb9d4bac343bff1212f56585b0c6fcd2b`. VICE 3.9 runs with no mounted disks, seed 1541 and units 8–11 set to type 1541, true drive emulation, idle method 0, virtual device traps and IEC filesystem devices disabled. The solo run sets the drive types to 0.

The [verifier](../../experiments/1541-mandelbrot/verify/trace.py) records C64 stopwatch readings. In the CSV, `rows_per_read` is 0 for solo, 1 for individual rows and 5 for a batch. Blank counters indicate that no progress sample was recorded.

| Event | Observation |
|---|---|
| `main` | Entry at `$080D` before graphics setup. |
| `launch` | Before the shared `U3`. The [last write](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/memrw.s#L48-L54) has been sent. In these boots, the last 19 destination bytes at `$06C0–$06D2` still read as zero. |
| `local` | Before a C64 worker starts. In the drive runs, all four program images now match the assembled segment and the four LISTEN bytes still match. In solo mode this label is visited five times. |
| `sample` | After the local plot and counter increment. Read `$C217` on the C64 and `$06F7` on the four drives. The drive addresses are individual again. |
| `join` | C64 arithmetic complete. Save both host output pages before receiving any replies. |
| `fetched` | One drive's ten rows have arrived and been plotted. |
| `done` | The whole bitmap is in memory. Subtract `main` here for the reported time. |
| `ready` | After the border change and raster wait. Check bitmap, 1,000 screen bytes, 1,000 color nibbles and drive output pages. |

Two more breakpoints serve the detailed runs. At `incoming` save each payload before plotting. At `paint` the next local line is ready but has yet to reach the display. The default capture takes ten screenshots at `paint`, eight at `incoming` and one at `ready`. The second boot of each build keeps just `main`, `done` and `ready` and checks for identical timings and final images. The progress counts describe snapshots at C64 stops. The monitor adds no reads to the serial bus.
