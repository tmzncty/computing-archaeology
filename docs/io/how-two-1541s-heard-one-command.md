# How two 1541s heard one command

In 1984 Gerald Neufeld gave Commodore owners a warning. When changing a floppy drive's device number, disconnect the other drives first. Otherwise the same command can change them all.[^neufeld]

That sounds useful. Could we send a program down the cable once, have two drives run it, then ask each for a different answer?

Yes, in the experiment below. The trick is to change only **half** of what the manual calls a device number.

## Historical record

Commodore described two attractions of the 1541 on the same page of its manual. The drive could process commands while the computer did other work. Its two serial connectors also let owners plug one device into the next. The C64 programmer's guide goes further. It describes a single talker sending data to several listeners.[^manual]

We have already [put the C64 and one 1541 to work together](when-the-c64-waited-for-its-drive.md). Adding a second drive brings up a question about the wiring. How does drive 8 know that a message is for drive 9?

It has to listen to the beginning of it.

The computer pulls the attention line, ATN, low **before** it transmits an address. Every device on the bus sees attention. The timing chart in the programmer's guide distinguishes two waits. A device must respond to attention within 1,000 microseconds. The chart gives the listener's subsequent hold-off a maximum of infinity.[^timing]

The drive has circuitry connecting attention and its acknowledge output to the shared DATA line. Its interrupt handler can mark attention pending and return to a calculation. The main loop processes the pending request after the command finishes.[^ack] So a busy drive can acknowledge attention promptly and still keep the computer waiting to send the address.

## Engineering reconstruction

### One listen address, two talk addresses

The drive ROM keeps two separate bytes in RAM. At startup it constructs a talk address from the hardware settings, then flips two bits with `EOR #$60` to make the listen address.[^addresses]

| Drive | LISTEN at `$77` | TALK at `$78` |
|---|---:|---:|
| 8 | `$28` | `$48` |
| 9 | `$29` | `$49` |

Neufeld's procedure writes two bytes starting at decimal 119, which is hexadecimal `$77`. Our program sends a one-byte memory write to drive 9 alone. It puts `$28` in that drive's `$77`. Both drives will now accept output addressed to 8. Their talk addresses still differ.

The C64 sends four blocks of machine code to listener 8 and issues one `U3` command. Both drives have the same 113 bytes beginning at `$0500`. Here are their first six bytes, in assembly.

```asm
lda $78
eor #$60
sta $77
```

Drive 8 computes `$48 XOR $60 = $28`. Drive 9 computes `$49 XOR $60 = $29`. Each drive has restored its usual listen address. The result is still in the accumulator, so the same code can choose a different job on each machine. The computer waits until it has finished its own work before requesting the two replies separately.

Sharing just the listener byte is our adaptation of a period warning. We have no evidence that Commodore supplied this as a way to launch parallel programs.

### Divide the chessboard

All three processors run [the same search](../../experiments/1541-team/search.inc). The puzzle is to place eight queens so that none can take another. Assign each starting column to exactly one processor. The subsequent rows have no such restriction.

| First queen | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| Processor | 8 | 8 | 9 | 9 | C64 | C64 | 8 | 9 |
| Complete boards | 4 | 8 | 16 | 18 | 18 | 16 | 8 | 4 |

The uneven assignment gives the three processors distinct answers. That makes a duplicate reply easier to spot. The [portable check](../../experiments/1541-pair/bus.py) derives the answers independently by testing column permutations.

## Experiment

We ran the [new C64 program](../../experiments/1541-pair/pair.s) in VICE 3.9 with a PAL C64C and two hardware-emulated 1541s. Both drives use the same DOS ROM. The disk mechanisms stay idle. All serial transactions go through the computer and drive firmware.[^trace]

### Why not just say LISTEN twice?

First we tried an address sequence with the drives at their ordinary numbers. Ask 8 to listen, then 9, then send the secondary address for command channel 15, keeping attention asserted. The C64's status byte reads zero after each of the first two calls. After the third it reads `$80`, device not present.

The last address bytes in the two drives explain the surprise. Drive 9 has `$28`. It heard the first address, found no match and waited for attention to end. Drive 8 has `$29`. It accepted the first address and dropped out on the second. Neither stayed to accept `$6F`, the secondary address.[^listen] This is how the tested ROM handles this particular sequence.

### Two separate starts

Next we uploaded the code separately, launched drive 8 and tried to launch drive 9. Inside the C64's first `LISTEN` for **9**, the monitor recorded the following.

| C64 stop | C64 cycle counter | Drive 8 attention pending | Drive 8 solutions | Drive 9 solutions |
|---|---:|---:|---:|---:|
| `$ED5A`, wait for DATA | 436,553 | 1 | 0 | 0 |
| `$ED66`, begin address bits | 522,861 | 0 | 20 | 0 |

Those two stops are 86,308 host cycles apart. By the time the computer could send the address of drive 9, drive 8 had finished its entire search. The two drive searches ran one after the other.

### One shared start

Now give both drives the common listen byte before uploading. Stop the C64 after it finds its tenth, twentieth and thirtieth solutions. The emulator lets us inspect drive RAM without making the C64 interrupt the search to ask for progress.

| C64 | Drive 8 | Drive 9 |
|---:|---:|---:|
| 10 | 1 | 6 |
| 20 | 7 | 20 |
| 30 | 10 | 27 |
| **34** | **20** | **38** |

All three counters advance between the intermediate stops. The last row comes after both replies. The computer has recovered the full 92.

### Where the time went

An intermediate trial keeps the two separate uploads and shares just the start. That lets us separate the benefit of overlapping the searches from the benefit of sending the code once.

| Program transfer | Start commands | C64 cycles from program entry through the sum |
|---|---:|---:|
| Two copies | 2 | 652,016 |
| Two copies | 1 | 573,157 |
| One copy | 1 | 368,902 |

Sharing the start saves 78,859 cycles after paying for the address change. Sending one copy saves a further 204,255. The larger saving came from leaving a copy of the program off the wire.

These are measurements of three ways to use two drives. For one puzzle, the [previous C64-only search](when-the-c64-waited-for-its-drive.md#pay-for-the-cable) took just 244,556 cycles on the same emulator configuration. Even our quickest two-drive run spent more than that once we include installation and collecting the results.

## What this teaches us

The machine that delayed a command for drive 9 was drive 8. The signal that asked everyone to pay attention had to come before anyone could know who the command was for.

Neufeld's warning gave us a way around that wait. For the few moments when both drives needed the same information, we let them answer to the same name. We saved the other byte of each name so they could tell themselves apart again.

[What if we added two more drives and two more rows to the board?](could-a-c64-keep-four-drives-busy.md)

## Sources

[^neufeld]: Gerald Neufeld, *1541 User's Guide*, Datamost, 1984, [pp. 95–96, changing the device number temporarily](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=95).
[^manual]: Commodore, *VIC-1541 Single Drive Floppy Disk User's Manual*, [p. 4, processing and daisy-chaining](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=7). *Commodore 64 Programmer's Reference Guide*, [p. 362, talkers and listeners](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-06-input_output_guide.pdf#page=28) and [p. 282, `CLRCHN`](https://www.commodore.ca/manuals/c64_programmers_reference/c64-programmers_reference_guide-05-basic_to_machine_language.pdf#page=74).
[^timing]: *Commodore 64 Programmer's Reference Guide*, [p. 365, Serial ATN and Figure 6-4, Bus Timing](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-06-input_output_guide.pdf#page=31). Compare the rows for ATN response and listener hold-off.
[^ack]: Commodore, [*Service Manual, Model 1540/1541 Disk Drive*, November 1985, “The Serial Interface”](https://www.radioedintorni.it/Immagini/RetroComputer/Riparazioni-1541/1541_Service_Manual-1985.pdf#page=12). See [attention interrupt](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ser.atn.s#L4-L28) and [idle loop](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/idle...sf.s#L10-L20) in the reconstruction for 901229-05.
[^addresses]: [RAM allocation](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ramvar.sf.s#L21-L27) and [initialization](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/dskint.sf.s#L153-L162). For the `U3` entry see [Commodore's drive manual, p. 39](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=42).
[^trace]: [Trace boundaries and source map](../references/1541-pair-source-map.md), [observations](../../experiments/1541-pair/trials.csv) and [instructions](../../experiments/1541-pair/).
[^listen]: [Drive address comparison](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ser.atn.s#L52-L79), [waiting for ATN release](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ser.atn.s#L121-L127) and [C64 serial output, including the missing-device path](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/serial4.0.s#L40-L117).
