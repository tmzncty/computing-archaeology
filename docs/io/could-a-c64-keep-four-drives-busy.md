# Could a C64 keep four drives busy?

When the Commodore 64 finished its first piece of the puzzle, it had found 146 solutions. Drive 8 had found 111. Drive 9 had 120, drive 10 had 144 and drive 11 had 117. There was no disk in any of them.

Those numbers come from a new program running in VICE. On this search the C64 and four 1541s together finished **4.37 times as fast** as the C64 alone, including the time to send the program down the serial cable and collect the answers.[^trace]

## Historical record

What did it mean to support four drives? A June 1984 advertisement for *The Clone Machine* made two promises on the same page. Item 9 said “Supports up to four drives”. Item 2 said “Copy with one or two drives”.[^clone]

Four was a convenient number for a 1541 owner. Two jumpers gave a choice of four device numbers at power-up, 8 through 11. A cable could go from the computer to the first drive and another from there to the next. All the drives shared the same serial bus. Several could listen to a transmission together. Only one could talk at a time.[^bus]

There is a lovely way to tell what a drive was doing in Kurt Zimmermann's 1991 instructions for rendering fractals. His program required a 1541 at address 8 because the drive calculated half the picture. The red light came on when the drive sent a raster line back to the computer.[^zimmermann]

In July 1993 Peter Klein reported on Matthias Weber's winning entry in a fractal competition. Under the heading “Transputer” he explained that the program enlisted the drive only when the calculation would be worth the time spent moving data over the serial bus.[^klein]

Both accounts describe work for one drive. The question we can test with four is how much useful work fits between one transmission to everybody and four separate replies.

## Engineering reconstruction

### Give the board two more rows

In [our two-drive experiment](how-two-1541s-heard-one-command.md#where-the-time-went), solving eight queens on a chessboard took 368,902 cycles including transfers. The C64 alone finished in 244,556. We needed a bigger puzzle that would still fit in a drive buffer.

Keep eight columns and eight queens. Make the board ten rows tall. Each queen must occupy a different row and a different column. That leaves exactly two rows empty. Choose those two rows and we have one independent search. There are 10 × 9 / 2 = **45 jobs**. Every legal position belongs to exactly one of them.

![For each pair of empty rows, the number of solutions and the machine assigned to find them](../../experiments/1541-four/jobs.svg)

Read across the top of the triangle. Drive 8 takes empty rows 1 and 2. What remains is an ordinary chessboard, with 92 solutions. Drive 9 takes rows 1 and 3. The gap opens up new diagonals and the count changes to 106. After drives 10 and 11 the C64 gets rows 1 and 6. Keep dealing jobs in that order across the whole triangle and each processor gets nine.

Now look at the 308 in the middle. With rows 5 and 6 empty, a queen on row 4 attacks squares **three** columns away on row 7. The [search routine](../../experiments/1541-four/rectangle.inc) shifts its two diagonal masks once for an ordinary step and once more for each empty row it crosses. The columns still fit in a byte. Even the answer to this one job needs two.

### Let each drive find its own jobs

The C64 temporarily changes the listen address of drives 9, 10 and 11 to match drive 8. It sends 181 bytes of code once, in six pieces, followed by one `U3` command to start all four copies. Each drive still has its own talk address in RAM.[^rom]

These are the first instructions each drive executes.

```asm
        lda $78       ; TALK is $48, $49, $4A or $4B
        eor #$60
        sta $77       ; restore the individual LISTEN address
        and #3
        tay           ; worker 0, 1, 2 or 3
```

The C64 starts the same search with 4 in Y. Each processor generates the pairs of empty rows in the same order and counts down to its turn. No one sends a list of jobs. No one needs the cable to ask for another one.

## Experiment

### Were all five making progress?

We stopped the emulated C64 after each of its nine jobs and read all five counters through the VICE monitor. The C64 program itself made no progress inquiries. Here are five of the [nine samples](../../experiments/1541-four/trials.csv).[^trace]

| C64 jobs finished | C64 | Drive 8 | Drive 9 | Drive 10 | Drive 11 |
|---:|---:|---:|---:|---:|---:|
| 1 | 146 | 111 | 120 | 144 | 117 |
| 3 | 370 | 434 | 482 | 426 | 431 |
| 5 | 890 | 993 | 1,075 | 973 | 904 |
| 7 | 1,154 | 1,489 | 1,490 | 1,436 | 1,181 |
| 9 | 1,546 | 1,776 | 1,662 | 1,586 | 1,258 |

Every counter advanced in every interval between the first seven samples. At the eighth, drives 9, 10 and 11 had reached their final counts. The C64 and drive 8 still had solutions to find. Equal numbers of jobs left some machines idle towards the end.

After its ninth job the C64 asked each drive in turn for two bytes. The four replies and its own subtotal added up to **7,828**. A [separate calculation](../../experiments/1541-four/board.py) checked the partition using row and column coordinates.

### Did the fourth drive earn its place?

We built the program five times. Each build solves the same 8 × 10 problem, dealing the jobs among the available processors. We timed from entry to the sum in memory, before checking or printing the answer.[^trace]

| 1541s | Jobs per processor | PAL C64 cycles | Speedup over C64 alone |
|---:|---:|---:|---:|
| 0 | 45 | 16,349,502 | 1.00× |
| 1 | 22 or 23 | 8,221,703 | 1.99× |
| 2 | 15 | 5,727,875 | 2.85× |
| 3 | 11 or 12 | 4,419,432 | 3.70× |
| 4 | 9 | 3,737,955 | 4.37× |

The fourth drive cut another 681,477 cycles. In that last run the C64 spent 379,617 cycles arranging addresses, uploading and starting the program, 3,236,336 on its own search and 122,002 collecting and adding the results. The work on either side of the local search took 13.4% of the total.

These timings describe one PAL configuration with matching drive ROMs. Physical drives, cables and their timing margins remain untested.

## What this teaches us

Zimmermann had to get a picture back. We could leave every successful chess position where it was found. That difference determines how much traffic has to pass through the one part of the machine that all four drives share.

In the old eight-by-eight trial even a single upload cost most of a solo search. Here each drive could spend nine jobs on the same instructions and send back two bytes of useful data. The four drives found 6,282 solutions between them. Eight bytes told the C64 how many.

[How long would it take to bring back a whole picture?](painting-mandelbrot-with-four-1541s.md)

## Sources

[^trace]: [Source map and measurement boundaries](../references/1541-four-source-map.md), [program and reproduction instructions](../../experiments/1541-four/) and [recorded observations](../../experiments/1541-four/trials.csv).
[^clone]: Creative Computer Systems, advertisement for *The Clone Machine*, [*TPUG Magazine*, June 1984, p. 62](https://www.tpug.ca/tpug-media/tpugmag/TPUG_Issue_04_1984_Jun.pdf#page=64).
[^bus]: Commodore, *VIC-1541 Single Drive Floppy Disk User's Manual*, [connecting additional drives](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=10) and [p. 40, device numbers](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=43). *Commodore 64 Programmer's Reference Guide*, [p. 362, talkers and listeners](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-06-input_output_guide.pdf#page=28).
[^zimmermann]: Kurt Zimmermann, [“3D Chaos,” *64’er*, October 1991, p. 28](https://kekse.biz/home/zines/64er/64er_1991_10.pdf#page=28) and [p. 33, “Weitere Tips,” item 6](https://kekse.biz/home/zines/64er/64er_1991_10.pdf#page=33).
[^klein]: Peter Klein, [“Fraktal-Rekord,” *64’er*, July 1993, p. 77](https://kekse.biz/home/zines/64er/64er_1993_07.pdf#page=77), paragraph beginning “Transputer”.
[^rom]: [Power-up addresses](../references/1541-four-source-map.md#why-four-drives), [two-drive addressing experiment](../references/1541-pair-source-map.md#shared-addressing) and [Commodore's drive manual, p. 39, user commands](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=42).
