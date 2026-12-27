# Why the floppy driver had to keep the date

In the MS-DOS 4.0 source, a routine called `CHECK_TIME_OF_ACCESS` asks whether someone might have swapped a floppy disk. Halfway through that job it updates the calendar.[^disk]

It needs elapsed time, perhaps two seconds. Why should it care which day it is?

Follow the call down into the IBM PC. At midnight the BIOS has one piece of news for the operating system. **The first caller to read the time takes that news away.** The disk driver might be that caller.

## Historical record

### Which timer was the clock?

The August 1981 *IBM Personal Computer Technical Reference* gives two answers. Page 2-4 assigns timer channel 0 to memory refresh and channel 1 to timekeeping. It also connects channel 1 to the highest-priority interrupt. Follow the traces in the same book's system board drawing on D-9 and those two channels trade places.[^overview][^board]

There is a way to settle the question for the board and firmware documented here. Compare where each output goes with the numbers the startup code loads into the Intel 8253 programmable interval timer.[^startup][^intel]

| Timer output | Destination on drawing D-9 | Startup settings in the printed listing |
| --- | --- | --- |
| OUT 0 | Timer interrupt, IRQ0 | Control word `36h`, mode 3. Two zero bytes to port `40h` select a count of 65,536. |
| OUT 1 | Flip-flop generating the refresh request for DMA channel 0 | Control word `54h`, mode 2. A single byte `12h` to port `41h` selects a count of 18. |
| OUT 2 | Speaker and cassette circuitry | Separately programmable. The clock calculation below uses only OUT 0. |

The **DMA channel** used for refresh really is channel 0. Its request comes from **timer channel 1**. The board drawing, startup instructions and timer handler agree on this assignment. The overview reverses it. The documents do not tell us how the discrepancy arose.

The board uses a 14.31818 MHz crystal. IBM describes a divide by three for the processor and a divide by four for the television color reference. On D-9 a flip-flop divides the peripheral clock again for the timer inputs. The BIOS listing gives a nominal timer input of 1,193,180 Hz.[^crystal][^board][^tick]

### The clock the caller sees

The timer delivers periodic interrupts. BIOS software builds the time of day out of them. The handler at `F000:FEA5` increments a low word in memory, carries into a high word and tests the pair against `0018:00B0` (1,573,040 ticks). At equality it clears both words and writes **1** into a separate byte. The handler also maintains the [diskette motor timeout](how-long-did-ibm-wait-for-a-floppy-motor.md) and invokes the user tick hook.[^tick]

| BIOS data address | Contents | Effect of reading via `INT 1Ah`, `AH=00h` |
| --- | --- | --- |
| `0040:006C` and `0040:006E` | Low and high tick words | Return high in `CX`, low in `DX`. The count keeps running. |
| `0040:0070` | Midnight has passed since the last read | Copy to `AL`, then clear the byte. |

The read routine masks ordinary interrupts while it takes the flag and the two words. Two callers can each receive a consistent reading of zero ticks just after midnight, yet obtain different values of `AL`. Setting the clock also clears the flag.[^read]

The handler stores one each time the count wraps. Two midnights without an intervening read leave the same value as one. The date itself must live elsewhere.

### Why checking a disk consumes a date change

The later IBM and Microsoft MS-DOS 4.0 source supplies the other half of the interface. Its clock driver maintains a word called `DAYCNT`, counting days from January 1, 1980. In `TIM$READ` it calls the BIOS, increments that word if `AL` is nonzero, and converts the ticks into a time with hundredths of a second.[^clock]

Now follow the removable-media path. For a floppy drive with a disk-change line, the source describes a check through the ROM. Without that line, the driver can use a shortcut if the last access was to the same drive. It estimates whether enough time has passed for someone to remove one disk and insert another.[^path]

That estimate requires a BIOS time read. The comment immediately after it explains the danger of losing the date change. The code shifts bit 0 of `AL` into the carry flag, then adds the carry to the shared `DAYCNT`. Only then does it subtract the previous access time. A second routine, `SET_TIM`, also accounts for rollover when recording an access.[^disk][^set]

The two readers use slightly different tests. The clock routine accepts any nonzero value. The media check takes the low bit. They agree for the zero and one produced by these IBM ROMs. Applying this analysis to a firmware implementation that counts days in `AL` would require checking the callers again.

## Engineering reconstruction

### Two useful rates from the same timer

Using the BIOS listing's nominal input, the two divisors give very different service intervals.

```text
18 / 1,193,180 seconds          ≈ 15.09 microseconds per refresh request
65,536 / 1,193,180 seconds      ≈ 54.93 milliseconds per timer tick
86,400 × 1,193,180 / 65,536     = 1,573,040.0390625 ticks per day
```

Using the convenient shorthand 18.2 ticks per second to reconstruct midnight would give 1,572,480 ticks, **560 ticks short**. The integer threshold in the ROM is much closer to the nominal calculation. Its difference from a 24-hour day at that input is about 2.15 milliseconds. The published frequency is rounded and the calculation assumes every interrupt is serviced. It cannot predict drift on an individual board.

The DOS conversion uses integer arithmetic equivalent to `ticks × 5 × 65,536 ÷ 59,659`, discarding the remainder.[^clock] The first four tick values give 0, 5, 10 and 16 hundredths. A field for hundredths lets programs express a time more finely than this clock can sample it.

### One tick later, did the disk change?

The example here assumes the same drive without a change line. The [follow-up on change-line drives](../memory/why-a-matching-floppy-serial-meant-unknown.md) traces an additional timer call after a drive switch and shows what the kernel does with an uncertain answer.

For a positive difference the driver accepts up to and including 36 ticks as recent. At 37 it reports uncertainty. Repeated checks with zero elapsed ticks get a separate safeguard. Starting with a cleared access counter, the fifth such check returns uncertainty even if the clock has stopped advancing.[^disk]

Consider two accesses exactly one tick apart. The driver subtracts the saved time as a 32-bit quantity. The BIOS clock wraps at a much smaller number.

| Saved ticks | Current ticks | Difference in the driver's arithmetic | Media decision |
| ---: | ---: | --- | --- |
| 1,000 | 1,001 | `00000001h` | Assume unchanged |
| 1,573,039 | 0 | `FFE7FF51h` | Unknown |

The nonzero high word sends the second case straight to the uncertain result. The code can preserve the date and give up the shortcut in the same call. It has no evidence that a disk actually changed.

A caller could instead read the tick words directly and leave the flag alone. That would make it responsible for reading a consistent pair across a carry, and for knowing the firmware's memory layout. The BIOS call handles that consistency problem but gives its caller a second obligation at midnight.

## Experiment

Run the [small model](../../experiments/pc-midnight/) from the repository root.

```bash
python experiments/pc-midnight/midnight.py
```

For a separate check, the [instruction-level experiment](../../experiments/pc-midnight/verify/trace.py) runs the April and October 1981 IBM timer and time-of-day handlers with two reassembled sections of the published MS-DOS 4.0 source. It begins with a synthetic day count of 100 and the last tick of that day. Both runs return `23:59:59.94` before the injected timer event.

| First reader after the event | What that reader does | Next DOS clock result, both ROMs |
| --- | --- | --- |
| DOS clock | Adds one to the day count | Day 101, 00:00:00.00 |
| DOS disk check | Adds the carry to the same day count | Day 101, 00:00:00.00 |
| Synthetic caller | Reads the BIOS directly and discards `AL` | **Day 100**, 00:00:00.00 |

The first row reports the clock call itself. In the other rows the clock call follows the named reader. The disk check returned *unknown* across midnight and *assume unchanged* in the 1,000-to-1,001 control run.

This deliberately pairs early firmware with a later consumer of its interface. It exercises selected routines in a 16-bit emulator with a synthetic memory layout. It omits a complete DOS boot, physical drive, real-time clock synchronization and crystal measurements. The source map gives [the exact inputs, edits for assembly and evidence limits](../references/pc-midnight-source-map.md).

## What this teaches us

The only part of the disk check that needed a calendar was the act of asking for the time. The BIOS made elapsed ticks and a one-use daily event available through the same call. That decision gave the floppy driver a small piece of the operating system's calendar to maintain.

## Sources

[^disk]: IBM and Microsoft, MS-DOS 4.0, [`MSDISK.ASM`, lines 299–361](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L299-L361) and [`ACCESSMAX`, line 132](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L132).
[^overview]: IBM, *Personal Computer Technical Reference*, 6025005, first edition, August 1981, [p. 2-4](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=23).
[^board]: IBM, [system board logic, D-9](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=316). Trace OUT 0 to IRQ0 and OUT 1 to the LS74 refresh request circuit.
[^startup]: IBM, [p. A-7, lines 387–427](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=200) and [p. A-11, lines 704–712](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=204).
[^intel]: Intel, *Peripheral Design Handbook*, February 1979, “8253/8253-5,” [pp. 1-44 to 1-45](https://bitsavers.trailing-edge.com/components/intel/_dataBooks/1979_Intel_Peripheral_Design_Handbook.pdf#page=49) and [p. 1-47, write operations](https://bitsavers.trailing-edge.com/components/intel/_dataBooks/1979_Intel_Peripheral_Design_Handbook.pdf#page=52).
[^crystal]: IBM, [p. 2-3, system board clock](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=22) and [D-2, clock generator](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=309).
[^tick]: IBM, [pp. A-77 to A-78, lines 5689–5744](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=270).
[^read]: IBM, [p. A-4, timer data](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=197) and [p. A-77, lines 5641–5687](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=270).
[^clock]: MS-DOS 4.0, [`MSCLOCK.ASM`, lines 187–291](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSCLOCK.ASM#L187-L291) and [`MSBDATA.INC`, lines 706–707](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSBDATA.INC#L706-L707).
[^path]: MS-DOS 4.0, [`MSDISK.ASM`, lines 236–275](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L236-L275).
[^set]: MS-DOS 4.0, [`MSDISK.ASM`, lines 1682–1710](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1682-L1710).
