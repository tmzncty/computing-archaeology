# Following midnight from the system board to MS-DOS

[Article](../architecture/why-the-floppy-driver-kept-the-date.md) · [Experiment](../../experiments/pc-midnight/)

## Resolve the timer assignment before calculating a rate

IBM, *Personal Computer Technical Reference*, 6025005, first edition, August 1981. These one-based PDF positions refer to the minus zero degrees scan, which includes extra front matter.

| Printed page | PDF page | Check |
| --- | --- | --- |
| 2-3 and 2-4 | [22–23](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=22) | The crystal feeds multiple uses. The channel assignments in the overview conflict with D-9. |
| D-2 and D-9 | [309](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=309), [316](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=316) | Follow PCLK to the LS175 stage on D-9. Its inverted output feeds back to D. Follow the timer outputs separately to IRQ0 and the LS74 refresh circuit. |
| A-7 and A-11 | [200](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=200), [204](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=204) | Lines 390–393 program timer 1, lines 420–427 set up DMA channel 0, and lines 708–712 program timer 0. Compare the object column to the April image at offsets `010Fh` and `02FEh` for the two timer setups. The October startup code differs. |
| A-4, A-77 and A-78 | [197](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=197), [270–271](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=270) | Compare the two-word counter and byte flag to the read, set and rollover paths. The low word compared at `FEBFh` is `00B0h`. OCR can confuse B with 8. |

Intel's *Peripheral Design Handbook*, February 1979, [8253/8253-5 control words and modes, pp. 1-44 to 1-45](https://bitsavers.trailing-edge.com/components/intel/_dataBooks/1979_Intel_Peripheral_Design_Handbook.pdf#page=49), explains the two counter selections. [Write operations, p. 1-47](https://bitsavers.trailing-edge.com/components/intel/_dataBooks/1979_Intel_Peripheral_Design_Handbook.pdf#page=52), explains the all-zero count. The Intel part specification establishes the meaning of the programming. IBM's drawing establishes the connections.

## Firmware and driver inputs

The [PCjs 5150 archive](https://www.pcjs.org/machines/pcx86/ibm/5150/rom/) supplies the April 24 and October 19, 1981 images. Their [decoded hashes and part numbers](pc-serial-timeout-source-map.md) are shared with the serial experiment. Mapping the 8 KiB images at `F000:E000`, the bytes from file offset `1E6Eh` up to but excluding `1EF3h` agree in both images. This covers the time service and tick handler. The two runs check the harness across the two inputs, with identical code in these handlers.

The [Microsoft archive](https://github.com/microsoft/MS-DOS/tree/2d04cacc5322951f187bb17e017c12920ac8ebe2) credits IBM and Microsoft for MS-DOS 4.00. Read the files under `v4.0/src/BIOS`. There are other trees in this repository.

| Routine | Evidence | What the verifier uses |
| --- | --- | --- |
| `TIM$READ` | [MSCLOCK.ASM 187–293](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSCLOCK.ASM#L187-L293) | Lines 200–290, from the read through the third word store. For packet byte order, trace the stores and compare the [write-side layout](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSCLOCK.ASM#L71-L77). The comment at lines 192–195 reverses the order within both time words. |
| `CHECK_TIME_OF_ACCESS` | [MSDISK.ASM 299–361](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L299-L361) | Lines 312–359, including the return label. The harness stops before the near return. `ACCESSMAX` is 5 on [line 132](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L132). |
| Shared data | [MSBDATA.INC 326–327](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSBDATA.INC#L326-L327) and [706–707](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSBDATA.INC#L706-L707) | Private test addresses for the byte access counter and word day counter. The caller supplies the saved drive timestamp. |

The [verifier](../../experiments/pc-midnight/verify/trace.py) checks both assembly file hashes after normalizing CRLF to LF. It removes comments, adapts hexadecimal notation and operand widths, and substitutes test addresses, drive field offsets and the threshold for assembly with GNU `as`. The branches and arithmetic come from the pinned source. The result is a reconstruction of two routines with their own test data layout. It does not establish the bytes in a shipped DOS executable.

The [later interrupt reference](https://fd.lod.bz/rbil/interrup/bios/1a00.html) also warns about a caller consuming the rollover indication and describes variation among BIOS and DOS versions. The argument here rests on the specific ROMs and source above.

Thanks to the maintainers of minus zero degrees, Bitsavers, PCjs and Microsoft's historical MS-DOS repository for keeping the hardware drawings, listings, firmware and source available for comparison.
