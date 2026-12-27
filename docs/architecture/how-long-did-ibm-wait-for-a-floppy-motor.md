# How long did IBM wait for a floppy motor?

Three passages in the September 1985 IBM PC AT *Technical Reference* suggest three answers for a read.

| Where you look | What you might expect when the motor starts |
| --- | --- |
| Diskette BIOS programming note, p. 5-98 | No startup delay. Retry the read if necessary.[^note] |
| Compatibility chapter, pp. 9-13 and 9-18–19 | A 625 ms minimum for reads, one second for writes.[^compat] |
| `MOTOR_ON` listing, p. 5-110 | At least one second on the BIOS timed path, with no read/write test.[^motor] |

All three answers turn up in IBM firmware. To see the difference between the last two, you have to change a parameter. **The default value hides the change in the code.**

[Run the experiment](../../experiments/floppy-motor-wait/) · [Check the five ROMs and printed listings](../references/floppy-motor-source-map.md)

## Historical record

### 1981 PC · Try the read

IBM's original PC manual gives the drive a 500 ms motor start time. It also advises programmers to reset the adapter and retry failed diskette operations, specifically mentioning motor startup as a reason to retry reads.[^drive]

In the BIOS listing, bit 7 of `MOTOR_STATUS` distinguishes a write. The low bits remember which motors are enabled. When the requested motor is already on, the common routine skips its startup delay. When it must turn drive A on, it writes `1Ch` to port `03F2h` and tests the write bit. A read can proceed straight to the seek code. A write takes the delay path.[^pc]

The stock start parameter is four eighths of a second. In each pass the code clears `CX` and executes a `LOOP` instruction that targets itself. The first decrement takes zero to 65,535. It takes 65,536 executions to reach zero again. Four passes give **262,144 executions**. That is an instruction count. The half second is the intended delay on the original machine.[^pc]

Skipping that loop does not make data arrive immediately. Seeking, finding a sector and completing a controller command still take time. The read can also fail. The programming advice gives the caller work to do in that case.

### January 1984 AT · Enforce two minimums

The first AT listing puts the distinction inside `GET_PARM`. For the motor start byte it tests the write bit. A read gets at least five eighths of a second. A write gets at least eight. A larger value survives. The March 1984 compatibility chapter describes these same minimums.[^early]

The January ROM's own table contains **eight**. Ask for that value on a read and the five-eighths floor is invisible. A useful test needs a shorter input.[^default]

There is a historical reason to try four. The 1981 PC used it. In the later MS-DOS 4.00 source, `IOSETUP` also saves the previous start byte and installs four for the small drive form factor. The cleanup code restores the original byte. The experiment changes a copy of the table directly. It makes no assumption about a particular drive being attached to a 1984 AT.[^dos]

### June 1985 AT · Ask the operating system first

The September reference's listing is dated June 10. Follow an ordinary read through the common read/write path. Even the check for a changed disk calls `MOTOR_ON` before sampling the input register. The BIOS can spend time starting the motor before it knows the state of the change line.[^path]

The helper `TURN_ON` distinguishes a newly enabled motor from a drive selection. A running motor requires no fresh startup wait. For a new motor the BIOS offers a multitasking hook through `INT 15h` with `AX=90FDh`. What happens next depends on the carry flag.[^motor][^hook]

1. If the hook returns carry set, the BIOS checks the motor again. If it stayed on, the hook has satisfied the wait. If it went off in the meantime, the BIOS starts it again.
2. If the hook declined or the motor had to restart, the BIOS reads the table byte, raises values below eight to eight and multiplies by 125,000. It asks `INT 15h` function `86h` to wait that many microseconds.
3. For this second service, carry set means the wait could **not** be performed. The fallback calls `WAITF` once per eighth of a second, each time with a count of 8,286. It watches bit 4 of port `61h`, the refresh indication.[^refresh]

The two carry tests have opposite practical consequences. The first can save a wait. The second can send the processor into a polling loop. The shipped June listing's default device-busy handler clears carry, leaving the timing to the BIOS.[^hook]

### A second clock turns the motors off

Starting the motor loads `FFh` into the countdown at `0040:0040`. At completion, `SETUP_END` replaces that value with byte 2 of the diskette table. The stock byte is `25h`, or 37 timer ticks. The startup byte at offset 10 uses eighths of a second. Mixing these units gives a very different idle time.[^off]

At about 18.2 ticks per second, 37 ticks are roughly two seconds. The exact interval also depends on where completion falls between ticks. The [clock interrupt](why-the-floppy-driver-kept-the-date.md) decrements **one shared byte**. At zero it clears the motor bits in `0040:003F` and writes `0Ch` to port `03F2h`.[^tick]

## Engineering reconstruction

Why keep a motor running after a request? Consider a program that reads a directory and then asks for a file. If both operations fit inside the idle interval, they can share a single startup. Stopping after every operation would make the second access pay for another start. Keeping a motor running indefinitely would conflict with IBM's instruction to turn idle drives off.[^drive] This is a tradeoff the mechanism permits. The sources here do not establish how IBM chose 37.

The shared counter also couples two drives. Suppose A finishes at tick zero. After 36 ticks, A has one tick left. Enable B and complete its operation before the next tick in this simplified schedule. Both motor bits are now set, and B's completion gives **both** motors another 37 ticks. A's off command moves from tick 37 to tick 73. A real B operation can itself take many ticks. The example compresses that interval to isolate the reset.

## Experiment

Run from the repository root.

```bash
python experiments/floppy-motor-wait/motor_wait.py
```

The [optional verifier](../../experiments/floppy-motor-wait/#optional-rom-check) ran selected instructions from five IBM images preserved by PCjs. Both 1981 PC images executed zero startup `LOOP` instructions on a cold read and 262,144 on a cold write. Starting with the motor bit already set removed the loop on both operations.

For the ATs, hold the motor initially off and have the operating-system hook decline the wait. Each cell gives **read / write** in milliseconds. January's numbers convert the actual parameter returned in `AH`. The 1985 numbers convert the microseconds requested in `CX:DX`.

| Table byte | January 1984 | June 1985 | November 1985 |
| --- | ---: | ---: | ---: |
| 8, stock table | 1,000 / 1,000 | 1,000 / 1,000 | 1,000 / 1,000 |
| 4, shorter input | **625 / 1,000** | **1,000 / 1,000** | **1,000 / 1,000** |
| 10, longer input | 1,250 / 1,250 | 1,250 / 1,250 | 1,250 / 1,250 |

The June ROM also reproduced the two-drive schedule. The trace issued `1Ch` for A, `3Dh` for B with A still enabled, then `0Ch` at tick 73. It issued another `0Ch` at tick 329. Why repeat the command when both motors are already off? The interrupt decrements zero to 255 on the next tick. After 256 ticks the byte reaches zero again. That second write records no additional motor stop.

The verifier supplies interrupt responses, an inactive change line and synthetic refresh samples. It counts instructions, requests and port writes. It neither measures spindle speed nor completes a physical disk read. The [source map](../references/floppy-motor-source-map.md) records the entry and exit points for each revision.

## What this teaches us

The 1985 note describes a behavior visible in the 1981 code. The 625 ms rule is visible in the January 1984 code. The later timed path enforces a third rule. The comparison cannot tell us how the manual was edited. It does show how a test confined to factory settings could miss an entire revision of the interface.

The same `WAITF` routine also [times the alarm when the AT rejects the refresh rate](how-the-at-timed-its-own-error-beep.md).

## Sources

[^note]: IBM, *Technical Reference*, PC AT, September 1985, [p. 5-98, diskette programming note](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=270). IBM scans here are preserved by minus zero degrees.
[^compat]: Same reference, [p. 9-13, minimum waits](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=439) and [pp. 9-18–19, type FDh split across the page break](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=444).
[^drive]: IBM, *Personal Computer Technical Reference*, first edition, August 1981, [p. 2-104, drive constants and comments](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=123) and [p. 3-6, BIOS programming tip](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=173).
[^pc]: IBM, August 1981, [pp. A-33–35, dispatch and write test](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=226), [startup loop](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=228), [p. A-41, diskette parameters](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=234) and [p. 2-91, motor bits](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=110).
[^early]: IBM, *Technical Reference*, PC AT, March 1984, [pp. 5-93–94, wait and GET_PARM](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_1502243_MAR84.pdf#page=235), [minimum comparisons](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_1502243_MAR84.pdf#page=236) and [p. 9-9](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_1502243_MAR84.pdf#page=387).
[^default]: IBM, March 1984, [p. 5-171, DISK_BASE](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_1502243_MAR84.pdf#page=313). Compare [September 1985, p. 5-192](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=364).
[^dos]: IBM and Microsoft, archived MS-DOS 4.00 sources, [diskette parameter layout](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDSKPR.INC#L1-L15), [temporary substitution](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1284-L1304) and [restoration](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1331-L1349).
[^path]: IBM, September 1985, [read and write dispatch](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=272), [common path](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=276), [MED_CHANGE](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=277) and [READ_DSKCHNG](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=286).
[^motor]: IBM, September 1985, [p. 5-110, MOTOR_ON](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=282) and [p. 5-111, TURN_ON](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=283).
[^hook]: IBM, September 1985, [p. 5-163, device codes](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=335) and [p. 5-175, default handler](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=347).
[^refresh]: IBM, September 1985, [p. 5-83, WAITF](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=255) and [p. 5-110, caller](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=282).
[^off]: IBM, September 1985, [SETUP_END](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=280), [TURN_ON](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=283) and [DISK_BASE](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=364).
[^tick]: IBM, September 1985, [p. 5-181, timer interrupt](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=353) and [p. 5-30, data area](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=202).
