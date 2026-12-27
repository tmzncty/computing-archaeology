# Three startup rules in five IBM ROMs

[Article](../architecture/how-long-did-ibm-wait-for-a-floppy-motor.md) · [Experiment](../../experiments/floppy-motor-wait/)

## Locate the images

The [PCjs 5150 archive](https://www.pcjs.org/machines/pcx86/ibm/5150/rom/) and [5170 archive](https://www.pcjs.org/machines/pcx86/ibm/5170/rom/) preserve the dumps. The two 1981 image links, part numbers and SHA-256 values are in the [serial study](pc-serial-timeout-source-map.md#from-a-printed-address-to-a-file-offset). The AT images are listed below.

| PCjs image | SHA-256 of decoded bytes |
| --- | --- |
| [January 10, 1984](https://www.pcjs.org/machines/pcx86/ibm/5170/rom/bios/1984-01-10/ATBIOS-REV1.json5) | `74e7b36b4ec0adc5ac3277a887579996c1d2aa755b9892ef3afe7485c10ce04f` |
| [June 10, 1985](https://www.pcjs.org/machines/pcx86/ibm/5170/rom/bios/1985-06-10/ATBIOS-REV2.json5) | `6fb653b58e678cb69b0f943a105c6c803b18a6db23d13c0abccec5b66c6ee652` |
| [November 15, 1985](https://www.pcjs.org/machines/pcx86/ibm/5170/rom/bios/1985-11-15/ATBIOS-REV3.json5) | `872febf7d7034bfadf72ed1936e06600eca72456b9ded41d15b7a284de20337d` |

For the AT dumps, decode only the width-8 values array. Symbol annotations following the array can also contain hexadecimal literals. The image should be exactly 65,536 bytes. The AT image begins at F000:0000, the 8,192-byte PC image at F000:E000. All offsets below are hexadecimal relative to segment F000. The date is at FFF5. The test supplies the diskette parameter pointer at physical 0078h, pointing to F000:EFC7 unless a copy is substituted.

## Compare the printed claims

These PDF positions count from the first page of the minus zero degrees scans, including front matter.

| IBM reference | Reading path |
| --- | --- |
| *Personal Computer Technical Reference*, August 1981 | Compare [the retry advice, p. 3-6](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=173) to [A-33 through A-35](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=226). Follow the operation flag from line 2333 to lines 2446 and 2488. The `LOOP` target is the instruction itself. [A-41](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=234) supplies the default byte 04h. |
| AT *Technical Reference*, March 1984 | [Page 5-89](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_1502243_MAR84.pdf#page=231) already carries the no-delay note. On [pp. 5-93–94](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_1502243_MAR84.pdf#page=235), the caller passes BX=20 decimal. `GET_PARM` shifts it right once, so the lookup is at byte 10. Compare [the two minimums](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_1502243_MAR84.pdf#page=236) with [the compatibility text, p. 9-9](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_1502243_MAR84.pdf#page=387). |
| AT *Technical Reference*, September 1985 | Compare [the note on p. 5-98](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=270), [the compatibility minimums on p. 9-13](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=439) and the [multitasking table](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=444). The entry for FDh continues onto [the next page](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=445). Follow [the actual comparison on p. 5-110](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=282) through the conditional branch at listing offset 0705h. |

The evidence establishes agreement between particular descriptions and earlier instructions. It cannot date the authorship of a comment or show that an editor copied it from a particular document.

## Execution boundaries

The [verifier](../../experiments/floppy-motor-wait/verify/trace.py) runs slices of decoded firmware. Entries and stops are linked offsets. Stops are exclusive. Each call resets the test stack and supplies the registers needed for that excerpt.

| Image | Start → stop | Observation |
| --- | --- | --- |
| Both 1981 PCs | EC87 → ED9E | Start with AH=2 or 3, AL=1, drive A, cylinder zero and sector one. Count executions at ED96. Stop just before the seek. Test cold and already running. |
| January 1984 | 22FB → 2347 | Enter the common motor sequence with the write bit supplied in 0040:003F. Decline the busy hook. Record AH after `GET_PARM`, before the delay loop. The two comparisons are at 2444 and 244D. |
| June 1985 | 21D7 or 21E3 → 244C | Enter read or write. Follow the media check via 24F9 and 29C6 to `MOTOR_ON` at 27C4. Inspect the minimum at 27E6 and the timed request at 27FD. Stop on return from the media check. |
| November 1985 | 2231 or 223D → 2598 | Follow 26C6 and 2BAD to 299F. Compare 29C2 with June's 27E6. Capture the request at 29D9. |
| June 1985, separate countdown test | 280D → 2858, 2703 → 271C, 486C → 487D | Run motor enable for a newly started drive, completion setup and the motor portion of each timer interrupt. Stop before the user tick hook. Compare both motor bits and the counter on every tick, as well as output commands. |

The 1985 trials start with drive A established (05h and 15h at physical 048Fh and 0490h). The change-line input at 03F7h returns zero. The November harness supplies CMOS values 80h, 00h and 20h for indices 0Dh, 0Eh and 10h respectively when requested. See IBM's [validity and diagnostic fields](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=75) and [drive types](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=77). No real port is accessed.

The main comparison declines `INT 15h` with AX=90FDh and accepts function 86h. The verifier records the requested microseconds instead of waiting. In additional June trials the hook handles the wait, the motor bit is cleared during that hook, or function 86h reports busy. The latter case supplies alternating high and low values of bit 4 at port 61h starting high. With these inputs, [WAITF](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=255) reads the port 66,288 times. A physical polling loop can sample the same level repeatedly.

The separate timer trial inserts B immediately after the 36th decrement. It omits elapsed time inside the synthetic operation. From [TURN_ON](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=283), [SETUP_END](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=280) and [the timer](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=353) we can recover command order without making a claim about motor inertia.
