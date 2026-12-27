# What did the Apple II bell return?

Silence the bell in Apple's `CONVERT` utility by making the sound routine return immediately. On one input path, the program now skips the branch that asks for another key. Silence it by loading zero into the accumulator before returning and the branch works again.

The clue is in a comment in the *ProDOS 8 Technical Reference Manual*. Between the promise of a pleasant tone and a warning about the accumulator, Apple tells programmers that the bell returns with the processor's **zero flag set**. The manual even names the branch instruction that can use it.[^convention]

## Historical record

### A sound the user could recognize

Apple put its bell example in the section on conventions for system programs, alongside advice on terminology and catalog formats. It calls the old Apple II bell an “Air-raid” bell and recommends a gentler tone so users could recognize a ProDOS program by ear.[^convention]

The older Monitor ROM checks for `$87`, the high-bit form of Control-G. It pauses, sets a counter to 192 and reads `$C030` at regular intervals. That address controls a toggle switch. Each access reverses the speaker drive. The value on the data bus is incidental.[^speaker][^rom]

The ProDOS example calls for 32 pairs of accesses to the same address. It puts a long delay on one side of the pair and a short one on the other. It also uses **stores**. That last detail is puzzling. The 1979 *Apple II Reference Manual* warns that a write first reads the location and will throw the switch twice, leaving it where it started.[^speaker]

We can check both claims against a single [archived ProDOS disk](../references/apple-ii-bell-source-map.md). It contains the Filer, which identifies itself as version 1.0.1, and the Convert utility. Each carries its own copy of the Monitor delay loop. The two bells disagree over whether to read or write.[^disk]

| Routine | Speaker instruction | Delay inputs, hexadecimal | Counter update |
|---|---|---|---|
| Monitor | `LDA $C030` | `0C` each time | Decrement Y |
| ProDOS manual | `STA $C030` | `02` and `20` | Decrement memory |
| `FILER.SYSTEM` | `LDA $C030` | `02` and `24` | Decrement memory |
| `CONVERT` | `STA $C030` | `02` and `24` | Decrement memory, then load it |

The manual supplies a convention and sample code. On this disk both utilities use a different long delay from the example. The disk alone cannot tell us which version of the code came first.

## Engineering reconstruction

### Can a store ring the bell?

Look at the address bus of the original NMOS 6502. Each instruction below starts with three reads to fetch its opcode and two address bytes. Here is what comes next, with X set to zero.[^bus]

| Instruction | Fourth cycle | Fifth cycle | Final switch state |
|---|---|---|---|
| `LDA $C030` | Read `$C030` | — | Reversed |
| `STA $C030` | Write `$C030` | — | Reversed |
| `STA $C030,X` | Read `$C030`, discard data | Write `$C030` | Restored |

The manual's warning fits the indexed case here. It overstates what plain absolute stores do. Even adding **zero** changes the transaction because the indexed store spends an extra cycle reading the target. The processor discards the byte. The switch has already reacted.

### Where the time went

On the [IBM AT](../architecture/how-the-at-timed-its-own-error-beep.md), a timer generates the tone while firmware decides when to turn it off. On this Apple II path, the time the CPU spends getting back to the switch determines the spacing of every transition.

The Monitor's `WAIT` counts down from the requested value, then from one less, and so on. With binary arithmetic, no interruptions and the branches on their original pages, each round starting at `k` costs `5k + 11` cycles except the final round, which saves one cycle. Add two for setting carry and six for returning.[^rom][^cycles]

```text
WAIT(n) = 7 + 11n + 5n(n + 1)/2       for n = 1 through 255
WAIT(2) = 44     WAIT(12) = 529     WAIT(32) = 2999     WAIT(36) = 3733
```

So adding four to the long delay costs 734 cycles. In `CONVERT` the extra load after the decrement adds just four cycles, all on the short side. It also leaves the final counter value in the accumulator.

## Experiment

The [experiment](../../experiments/apple-ii-bell/) counts bus cycles. An optional verifier executes the two ROM images separately and extracts both utilities from the disk. It checks the time and direction of **every** access to `$C030` against the model. The two Monitor runs agree.

| Routine | Accesses | Repeating gaps in CPU cycles | Nominal repetition rate |
|---|---:|---:|---:|
| Monitor | 192 reads | 546, 546 | 936.8 Hz |
| Manual example, reconstructed | 64 writes | 3,011, 65 | 332.6 Hz |
| Filer | 64 reads | 3,745, 65 | 268.5 Hz |
| Convert | 64 writes | 3,745, 69 | 268.2 Hz |

Use the nominal 1.023 MHz CPU clock and divide by the sum of two successive gaps.[^clock] In the Monitor the two states each take half the period. In the Filer the shorter state takes just 1.71%. This describes the electrical command. Perceived loudness and the movement of a particular speaker remain unmeasured.

Replace both stores in a private copy of `CONVERT` with indexed stores and leave X at zero. The trace now contains 128 accesses. Every read is followed one cycle later by a write to the same address. Each pair restores the switch. A model that sees only the final store misses half the activity.

### An experiment in silence

At `$4989`, `CONVERT` calls a routine that reads a key through the Monitor. On a rejected input it calls the bell at `$4999`. The very next instruction, `BEQ $4989`, branches if the zero flag is set. No comparison intervenes.[^caller]

Start immediately after the input call with carry clear and the accumulator holding `$87`. Comparing it to `$8D` leaves the zero flag clear. Keep the caller unchanged and vary only what happens at the bell entry.

| Bell implementation | Switch accesses | Zero flag on return | Next instruction after the branch |
|---|---:|---:|---|
| Archived `CONVERT` | 64 | 1 | `$4989`, ask again |
| Return immediately | 0 | 0 | `$499E`, fall through |
| Load zero and return | 0 | 1 | `$4989`, ask again |

The final pass through the real loop loads the exhausted counter, setting the zero flag. `RTS` preserves it. A bare return preserves the earlier failed comparison instead.[^flags] The two silent trials stop at the branch destination. They establish the difference in control flow without predicting what the rest of the application would do.

## What this teaches us

Apple gave programmers a way to make separate programs sound related. The two utilities here differ by four cycles per period and even drive the switch in opposite bus directions. A caller could tolerate that variety and still depend on a single bit left behind when the sound ended.

## Sources

[^convention]: Apple Computer, *ProDOS 8 Technical Reference Manual*, section 5.4, [p. 101, conventions](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/os/prodos/ProDOS-8-Tech-Ref.pdf#page=119) and [p. 102, example and exit conditions](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/os/prodos/ProDOS-8-Tech-Ref.pdf#page=120). Page links use the digital transcription preserved by Apple2.org.za.
[^speaker]: Apple Computer, Christopher Espinosa, *Apple II Reference Manual*, copyright 1979, [p. 20, “The Speaker”](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/hardware/machines/a2_reference_manual_alt.pdf#page=31). The warning concludes on [p. 22](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/hardware/machines/a2_reference_manual_alt.pdf#page=33) after a full-page figure.
[^rom]: Same reference, [p. 146, `BELL1` and `BELL2`](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/hardware/machines/a2_reference_manual_alt.pdf#page=157) and [p. 147, `WAIT`](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/hardware/machines/a2_reference_manual_alt.pdf#page=158). Compare [Apple II](https://github.com/AppleWin/AppleWin/blob/d3c98baeca3d1b79651080fcc0fb8a4528bf0b78/resource/Apple2.rom) and [II Plus](https://github.com/AppleWin/AppleWin/blob/d3c98baeca3d1b79651080fcc0fb8a4528bf0b78/resource/Apple2_Plus.rom) images preserved by AppleWin.
[^disk]: Asimov archive, [`ProDOS_1.0.1_filer.po`](https://mirrors.apple2.org.za/ftp.apple.asimov.net/images/masters/prodos/ProDOS_1.0.1_filer.po), `FILER.SYSTEM` file offset `$58C0` and `CONVERT` offset `$1B8B`. See the [source map](../references/apple-ii-bell-source-map.md) for directory entries, image hashes and address calculations.
[^bus]: MOS Technology, *MCS6500 Microcomputer System Hardware Manual*, 2nd ed., January 1976, [Appendix A, single-cycle execution](https://xotmatrix.com/6502/6502-single-cycle-execution.html), tables A.2.3, A.3.2 and A.3.4. The indexed example has no page crossing.
[^cycles]: Same [Appendix A](https://xotmatrix.com/6502/6502-single-cycle-execution.html), particularly A.4.2 for absolute decrement and A.5.1–3, A.5.7–8 for stack operations, calls, returns and branches.
[^clock]: *Apple II Reference Manual*, [p. 90, system timing](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/hardware/machines/a2_reference_manual_alt.pdf#page=101).
[^caller]: `CONVERT` offsets `$2649` and `$2989–$299D` in the [disk image](https://mirrors.apple2.org.za/ftp.apple.asimov.net/images/masters/prodos/ProDOS_1.0.1_filer.po). The input routine calls `$FD0C`. See [`RDKEY`, p. 148](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/hardware/machines/a2_reference_manual_alt.pdf#page=159).
[^flags]: Masswerk, [6502 instruction reference, `LDA`](https://www.masswerk.at/6502/6502_instruction_set.html#LDA), [`RTS`](https://www.masswerk.at/6502/6502_instruction_set.html#RTS) and [`BEQ`](https://www.masswerk.at/6502/6502_instruction_set.html#BEQ).
