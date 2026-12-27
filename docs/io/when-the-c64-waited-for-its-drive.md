# When the C64 waited for its drive

The Commodore 64 has found 28 ways to place eight queens on a chessboard. That finishes its share. It tries to ask the 1541 floppy drive how many the drive has found.

At this instant the drive's answer would be 30. The C64 eventually reads 64. What kept it from picking up the unfinished count?

In [the previous experiment](eight-queens-in-a-1541.md) the drive did all the searching. This time a new C64 program puts both processors to work on the same puzzle. We can watch the two counts climb, catch the host waiting in its own ROM and measure what we spent getting the program down the cable.

## Historical record

### Sending the last character

Commodore documented commands for writing bytes into drive memory and starting routines there. On a freshly initialized 1541 the command `U3` transfers control to `$0500`, the start of buffer 2.[^manual]

Suppose a C64 program has addressed the drive's command channel and called the KERNAL routine `CIOUT` twice, first with `U` and then with `3`. Where is the three?

It is still in the C64. The first call saves a character. Each subsequent call sends the previous one and saves the new one at `$95`. The program can keep sending characters without knowing in advance which will be the last. When it calls `UNLSN` to finish, the KERNAL sends the saved byte with the end-of-information signal, then tells the listeners to stop listening.[^send]

On the other end, the 1541 marks a complete command as waiting. Its idle loop picks up the command, and the user command handler calls the routine through a jump table.[^receive] The C64's return from `UNLSN` gives us a place to start useful work while the drive has a job of its own.

### What if the computer comes back early?

The serial bus has an attention line, ATN. Commodore's service manual shows the signal reaching the drive's interface chip and an acknowledge circuit connected to DATA. The hardware can respond to attention before the drive's program has dealt with the request.[^circuit]

There are two quite different pieces of code in the drive ROM. An interrupt handler records attention in a flag at `$7C` and returns. Later, the idle loop checks that flag **after** the command interpreter returns. The full attention handler clears the flag and handles the bus transaction.[^attention]

That interval matters for a program running inside a command. The processor can notice the host, return from the interrupt and keep placing queens.

## Engineering reconstruction

Use the column of the first queen to divide the work. Give the drive A through D and the C64 E through H. Every complete arrangement has exactly one queen in its first row, so a solution belongs to exactly one processor. Neither needs to ask the other about a move.

The [same assembly source](../../experiments/1541-team/search.inc) builds both searches. The drive starts with the mask `00001111` and the computer with `11110000`. Both try the lowest available bit first. We count all placements, including reflected boards. A solver interested only in the total could exploit symmetry and cut out work. Here we want the same search tree for the solo and shared runs.

The [C64 program](../../experiments/1541-team/team.s) measures out the job in four steps.

1. Send 100 bytes of drive code in four `M-W` commands. Keep the code in place for all three runs.
2. Send `U3`. Once `UNLSN` returns, search the remaining starting columns on the C64.
3. Ask for one byte at drive address `$05C0` using `M-R`. Read the count and the terminating carriage return.
4. Add the two counts, check the serial status and compare the total with the C64's own full search.

There is no shared memory, periodic progress request or guessed delay in the program. The monitor looks inside both machines for our benefit.

## Experiment

We ran the BASIC-loadable program in VICE 3.9 with a PAL C64C and a hardware-emulated 1541 at device 8. The C64 KERNAL, drive DOS, interrupts and serial transfers all run in the emulator. The [source map](../references/1541-team-source-map.md) gives the ROM identities, host breakpoints and timing boundaries.[^run]

### Catch both processors working

Stop the C64 immediately after it increments its own count. Read the corresponding byte from the drive without sending a bus command. These are three stops in the first shared run.

| C64 cycles since return from `UNLSN` | C64 count | Drive count |
|---:|---:|---:|
| 16,190 | 10 | 1 |
| 44,507 | 23 | 9 |
| 73,426 | 37 | 22 |

Both counts advance before the C64 starts asking for a reply. At the end each machine has found 46 solutions. That final sum alone would also fit a perfectly sequential run.

### Make the C64 arrive too soon

Give the drive one more column, A through E. Now the computer finishes its 28 boards early. Watch what happens during the very first `LISTEN` of the read request.[^wait]

| C64 stop | C64 count | Drive count | Attention pending on drive |
|---|---:|---:|---:|
| About to request the result | 28 | 30 | 0 |
| `$ED5A`, waiting for DATA to go high | 28 | 30 | 1 |
| `$ED66`, ready to send address bits | 28 | 64 | 0 |

The two KERNAL stops are 54,014 C64 cycles apart. The computer has spent that time getting ready to send the device address. **It hasn't even sent the M in `M-R` yet.** By the time the drive can accept the command, the routine has returned and the count is final. This explains why the computer reads 64 without polling a completion byte.

The waiting loop also has a cost. If our routine never returned, this path would offer the host no useful deadline. The experiment assumes short, terminating work and an otherwise idle drive.

### Pay for the cable

For the even split, installing the program takes 187,571 C64 cycles. The first complete shared run after installation costs another 158,492, including launch and readback. Compare the cumulative cost of actually running the search several times.

![The solo C64 finishes one and two runs sooner. With the upload included, three shared runs finish in 662,886 cycles against 734,503 solo.](../../experiments/1541-team/timing.svg)

| Searches completed | C64 alone | C64 and drive, including one upload | Cycles saved by sharing |
|---:|---:|---:|---:|
| 1 | 244,556 | 346,063 | −101,507 |
| 2 | 489,786 | 504,263 | −14,477 |
| 3 | 734,503 | 662,886 | +71,617 |

Only the third run earns back the upload. These are repeated measurements of the same puzzle with a reusable program. A player who wanted one answer could stop after the first solo search.

### An uneven score can be a good split

One final trial gives the drive the middle four columns, C through F. It finds **68** solutions while the C64 finds **24**. This pairing finishes three runs in 651,844 cycles, the fastest of the three splits tested.

| Drive starts | Drive placements | C64 placements | Drive solutions | C64 solutions | Shared cycles for three runs |
|---|---:|---:|---:|---:|---:|
| A–D | 1,028 | 1,028 | 46 | 46 | 662,886 |
| A–E | 1,299 | 757 | 64 | 28 | 729,871 |
| C–F | 1,072 | 984 | 68 | 24 | 651,844 |

A placement includes every legal partial board reached on the way down the search tree. Starting at B1 reaches 265 such boards and yields eight solutions. Starting at C1 also reaches 265 and yields sixteen. Most of the work disappears from the final score. The [portable experiment](../../experiments/1541-team/) counts those paths and checks the measurements against all 92 solutions.

## What this teaches us

The useful interval begins when the C64 lets go of the bus. It ends when the host needs the drive again. A single byte is enough to combine these two searches. Even so, moving the instructions into the drive took longer than running one shared search with them already there.

The timing applies to this program and emulator configuration. It leaves the disk mechanism idle and gives the routine exclusive use of a sector buffer. We have no physical-drive measurements or evidence that Commodore shipped a parallel queens solver.

What happens if the computer wants to talk to a different drive while the first one is thinking? See [How two 1541s heard one command](how-two-1541s-heard-one-command.md).

## Sources

[^manual]: Commodore, *VIC-1541 Single Drive Floppy Disk User's Manual*, [pp. 38–39, memory and user commands](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=41). For the corrected spelling of memory commands see Gerald Neufeld, *1541 User's Guide*, Datamost, 1984, [pp. 358–360](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=358).
[^send]: C64 KERNAL, [`CIOUT` and `UNLSN`](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/serial4.0.s#L143-L184) and [how `LIST1` sends the buffered byte](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/serial4.0.s#L11-L38).
[^receive]: Reconstructed 1541 DOS, [command buffer and end-of-information handling](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/tst2.s#L179-L191), [idle loop](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/idle...sf.s#L1-L26) and [user command dispatch](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/block.s#L1-L23).
[^circuit]: Commodore Business Machines, *Service Manual, Model 1540/1541 Disk Drive*, November 1985, PN-314002-01, [“The Serial Interface,” diagram and text, PDF page 12](https://www.radioedintorni.it/Immagini/RetroComputer/Riparazioni-1541/1541_Service_Manual-1985.pdf#page=12).
[^attention]: [Drive IRQ dispatch](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/irq.s#L4-L29), [attention interrupt and service routine](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/ser.atn.s#L4-L36), [1541 idle loop after the command](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/idle...sf.s#L15-L20) and the [1541-II variation](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/vector.s#L106-L110).
[^run]: [Recorded checkpoints](../../experiments/1541-team/trials.csv) and [VICE reproduction script](../../experiments/1541-team/verify/trace.py). All times are elapsed cycles on the emulated C64 clock.
[^wait]: C64 KERNAL, [`ISOUR`, `NOEOI` and `ISR01`](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/serial4.0.s#L45-L76), [sampling the serial port](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/serial4.0.s#L280-L287). The 54,014 cycles include leaving the wait loop and preparing the bit count.
