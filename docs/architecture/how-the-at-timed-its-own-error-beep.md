# How the IBM AT timed its own error beep

Give two IBM PC AT ROMs exactly the same sequence of port reads. The June 1985 ROM orders one long beep, one short beep and a halt. The November ROM continues its power-on self-test.

The bit that decides whether to sound the alarm also tells the BIOS when to **stop** sounding it. We can follow both jobs through a single port, then interrupt the second job without disturbing the first.

## Historical record

### Three jobs at port 61h

The AT has three counters in its 8254-2 timer. Channel 0 feeds the system timer interrupt. Channel 1 requests memory refresh about every 15 microseconds. Channel 2 can drive the speaker. The BIOS names bit 4 of port `61h` the refresh test bit. The two low bits of that same port control the gate of timer 2 and the speaker data enable.[^board]

IBM's listings show three different questions the firmware asks of bit 4.

| Where | Question | What advances the count? |
|---|---|---|
| Power-on checkpoint `09h` | Can I see high and then low? | Every port read |
| Checkpoint `11h` | How much work fits into 256 high/low pairs? | Every port read |
| `WAITF` inside the alarm | Has the requested interval passed? | A sample that differs from the saved value |

At `09h`, `CX` starts at zero. Each loop decrements it, so the first read leaves `FFFFh`. The first loop repeats while the bit is low. The second repeats while it is high. They share one budget. Either loop exiting with `CX = 0` sends control to a halt, even if the desired level arrived on read 65,536.[^early]

At `11h`, the BIOS clears `CX` again. This time it also clears the eight-bit `BL`, decrements it after each pair and repeats until it reaches zero again. That gives 256 pairs. The code compares the remaining `CX` against two limits. Outside them it loads `DX = 0101h`, calls `ERR_BEEP` and halts. The two bytes specify the long and short counts.[^june][^nov][^alarm]

### A change at just one end

Both editions print the machine operands. The [archived ROMs](../references/at-refresh-beep-source-map.md) agree. For a run with fewer than 65,536 reads, subtract the remaining `CX` from 65,536 to recover the read count. The unsigned branches accept equality at both ends.[^june][^nov]

| ROM date | Accepted `CX` | Accepted port reads |
|---|---|---:|
| June 10, 1985 | `F8A7h` through `F9FDh` | 1,539–1,881 |
| November 15, 1985 | `F600h` through `F9FDh` | 1,539–2,560 |

The smaller hexadecimal constant allows **more** reads. The minimum stays put. The two versions have identical polling instructions.

## Engineering reconstruction

Imagine speeding up the processor while keeping the refresh interval fixed. A faster polling loop could fit more reads between changes of the bit. Slower changes of the bit could do the same thing. The test observes a relationship between the two rates. It cannot tell which side moved.

That direction of change is interesting given the boards. The June image is associated with a 6 MHz AT and the November image with an 8 MHz AT. IBM's revised performance table gives different bus cycle times for the two clock rates and the same nominal refresh interval.[^boards] The wider window would accommodate more polling work. The sources here do not establish how IBM chose `F600h`. Multiplying a read count by a CPU clock ratio would ignore bus timing, loop overhead and the phase of the first sample.

### Timing the complaint

`ERR_BEEP` saves the flags and masks ordinary interrupts. Waiting for the usual timer interrupt to advance a software tick would be awkward here. Instead, `BEEP` programs channel 2 for pitch, sets the two low bits at `61h` and calls `WAITF` repeatedly to time the tone. It then clears the low bits and waits once more before restoring the speaker state. The [floppy motor fallback](how-long-did-ibm-wait-for-a-floppy-motor.md) calls this same delay routine.[^alarm][^wait]

Inside `WAITF`, a read that matches the saved value costs **no count**. The code masks the new sample with `10h` and compares it with the caller's `AH`. Only a mismatch updates `AH` and decrements `CX`. The routine restores `AX` on return. A caller passing an unmasked byte can therefore get the first count immediately. Two changes between reads can disappear entirely. There is no separate limit on equal samples.[^wait]

## Experiment

Run the [standard-library model and optional ROM trace](../../experiments/at-refresh-beep/). Start with the bit low. Supply this sequence of bit 4 values 256 times, one value per read.

```text
0 0 0 1   1 1 1 0
      ^         ^
   found high   found low
```

Eight reads per pair give 2,048 reads and `CX = F800h`. Both images reached that value. The June image branched to the alarm and the November image passed. With 2,561 reads both took the error branch. The verifier also checks each boundary and its nearest rejected neighbor.

For the full alarm trace, let the bit alternate on successive reads after the test. Start with the speaker off and manufacturing mode clear. Both error paths made **135 calls** to `WAITF`. The table groups them by the state of the speaker. Times use the listing's nominal 1,193,180 Hz and a refresh reload of 18, about 15.086 microseconds per count.[^wait][^reload]

| Phase | Channel 2 | Requested counts | Nominal duration |
|---|---:|---:|---:|
| Long tone | 1,280 divisor, 932.2 Hz | 112 × 1,035 | 1,748.7 ms |
| Silence before short tone | off | 1,035 + 49,715 | 765.6 ms |
| Short tone | 1,208 divisor, 987.7 Hz | 18 × 1,035 | 281.0 ms |
| Silence before return | off | 1,035 + 33,144 + 33,144 | 1,015.6 ms |

There is a small trap in both printed listings. Line 191 describes the pause after the long beep as “2/3 SECOND”. The operand is `C233h`, or 49,715. That works out to **750 ms** for this call alone. The extra 1,035 counts inside `BEEP` explain the rest of the gap.[^alarm] These are requested intervals. The trace measures neither elapsed time nor sound.

Finally, change only what happens **after** a failing rate test. Hold bit 4 low. In both runs, after more than 120,000 further reads, the first tone was still enabled and the CPU was polling inside `WAITF` when the harness stopped it. Holding the bit low from checkpoint `09h` instead reached the earlier halt without any speaker command.

## What this teaches us

A signal can be regular enough to time a warning even when its rate fails a diagnostic. A signal that stops changing poses a different problem. The early test has an independent way to give up. The sound routine depends on continued changes to reach its own off switch.

The experiment changes the indication read by the CPU while keeping memory and instruction execution intact. A real loss of DRAM refresh could also damage the state needed to run the diagnostic. No particular sound on a faulty machine follows from this trace alone.

For a machine where the CPU times every speaker transition, see [What did the Apple II bell return?](../interaction/what-did-the-apple-ii-bell-return.md).

## Sources

[^board]: IBM, *Technical Reference*, PC AT, September 1985, [p. 1-22, system timers](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=38), [p. 1-24, RAM subsystem](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=40) and [p. 5-32, port bit assignments](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=204). IBM scans preserved by minus zero degrees.
[^early]: IBM, September 1985, [p. 5-41, loops C28 and C29](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=213) and revised edition, March 1986, [p. 5-33](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=266).
[^june]: IBM, September 1985, [pp. 5-45–46, checkpoint and speed test](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=217), especially [lines 1884–1909](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=218).
[^nov]: IBM, March 1986, [p. 5-22, rate limits](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=255) and [pp. 5-37–38, checkpoint and comparisons](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=270). See [lines 1916–1955](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=271).
[^alarm]: IBM, September 1985, [p. 5-82, `ERR_BEEP`](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=254) and March 1986, [p. 5-74, same operands and comment](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=307).
[^boards]: Minus zero degrees, [IBM 5170 motherboard versions, speed and BIOS dates](https://www.minuszerodegrees.net/5170/motherboard/5170_motherboard_revisions.htm). IBM, March 1986, [p. 1-7, 6 and 8 MHz performance](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=22).
[^wait]: IBM, September 1985, [p. 5-83, `BEEP` and `WAITF`](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=255) and March 1986, [p. 5-75](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=308), particularly lines 222, 244–265 and 282–295.
[^reload]: IBM, March 1986, [p. 5-32, lines 1335–1336, output to timer 1](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=265). The [hardware table](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=37) gives 1.193182 MHz. Calculations here use the slightly rounded BIOS divisor convention.
