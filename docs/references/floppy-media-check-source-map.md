# Tracing a floppy change indication into the DOS buffer cache

[Article](../memory/why-a-matching-floppy-serial-meant-unknown.md) · [Experiment](../../experiments/floppy-media-check/)

## Read the signal at each boundary

The page links count from the first PDF page, including covers.

| Document | Printed location | What to check |
| --- | --- | --- |
| TEAC, *FD-235HF-A529/A540/A591 Micro Floppy Disk Drive Specification*, rev. B, Bitsavers | [20](https://bitsavers.trailing-edge.com/pdf/teac/floppy/FD235/FD-235HF-A529_A540_A591_Specification_Rev_B.pdf#page=23), [23](https://bitsavers.trailing-edge.com/pdf/teac/floppy/FD235/FD-235HF-A529_A540_A591_Specification_Rev_B.pdf#page=26), [31](https://bitsavers.trailing-edge.com/pdf/teac/floppy/FD235/FD-235HF-A529_A540_A591_Specification_Rev_B.pdf#page=34) | Compare the assertion and clearing conditions to figure 8.3-4. Check the strap before assigning a function to pin 34. The specification is a separate device example. Its date is left open. |
| IBM, *Technical Reference*, September 1985, 5170 scan at minus zero degrees | [5-98](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=270), [5-103](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=275), [5-114](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=286) | Read the contract for functions 15h and 16h, then follow the status call from offset 024Bh into `READ_DSKCHNG`. |
| Same IBM listing | [5-105–106](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=277) | Follow `MED_CHANGE` through two seeks and the second line sample at 0443h. Keep this path separate from function 16h. |

On 5-114 the exit comment at lines 1918–1919 associates zero flag 1 with an active line. Check the object column. `BA F7 03` loads DX with 03F7h, `EC` reads AL, `A8 80` tests bit 7 and `C3` returns. A set bit clears the zero flag. On 5-103 the caller's `JZ FINIS` skips setting status 06h when the bit is clear. The second sample on 5-106 also skips the timeout when the bit is clear. Both callers agree with each other. This describes the register visible to the processor, independently of the cable's electrical polarity.

## Follow one request through the archived sources

Use Microsoft's [pinned archive](https://github.com/microsoft/MS-DOS/tree/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src) of the IBM and Microsoft 4.00 sources. Follow the ordinary removable-drive path with change-line code retained, the [normal marker](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSBDATA.INC#L249-L250) present and no fabricated BPB.

| Question | Where to look |
| --- | --- |
| What does the driver know before the call? | [MSINIT](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSINIT.ASM#L916-L935) marks support on AH=2. [CHECKROMCHANGE](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MS96TPI.INC#L486-L513) tests a saved software flag. When set, it can send control straight to the volume check. |
| When does DOS consult the timer? | [MEDIA_PATCH](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L216-L275) calls [MEDIACHECK](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MS96TPI.INC#L53-L106). Trace both calls to [CHECK_TIME_OF_ACCESS](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L309-L361), one inside `LOSECHNG` and one outside for drives without the line. |
| How does a number survive a new boot-sector read? | [GET$BPB](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L367-L391) sets `Set_ID_Flag` to 1 and resets it after `GETBP`. [MOVBPB](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L718-L765) gates the copy on 1. The direct `GETBP` call at [MEDIADOVOLID](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MS96TPI.INC#L100-L106) does not request this copy. |
| Which answer reaches the kernel? | Compare [lines 169 and 223–246](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MS96TPI.INC#L165-L246). The [request store](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L269-L274) precedes the extra processing for a negative result. [FAT.ASM](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/DOS/FAT.ASM#L496-L516) ORs the result byte with the previous first-access value. A nonzero previous value can change the decision. |
| Why inspect both the count and the individual buffers? | The [count belongs to a hash entry](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/INC/BUFFER.INC#L59-L70). The [search](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/DOS/FAT.ASM#L547-L610) must still match the unit and bit 6. Compare the tests at `NBUFFER` and `OLDDRV2`. |
| Which serial formats are in scope? | [DISKCOPY](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L1025-L1075) accepts a media descriptor with upper nibble F and either 28h or 29h. The driver's extended comparison uses [41 decimal](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/INC/BOOTFORM.INC#L7-L8). The common example uses 29h. |

## What the verifier extracts

The optional [trace script](../../experiments/floppy-media-check/verify/trace.py) checks whole-file SHA-256 digests with CRLF normalized to LF before extracting these one-based line ranges. It uses GNU assembler in 16-bit Intel syntax and supplies a flat memory layout. The source archive and built binaries stay outside this repository.

- `CMD/DISKCOPY/DISKCOPY.ASM`, 1065–1073. Supply the two saved date words on the stack and the time in CX and DX. Redirect the two output locations to scratch memory and check both copies.
- `BIOS/MS96TPI.INC`, 213 and 230–246. Start SI at a sentinel and stop at the jumps to `VID_NO_Changed` or `Changed_Drv`. The flag housekeeping beyond those jumps is inspected in source only.
- `DOS/FAT.ASM`, 508–516, 547, 555–567, 569–570, 578–588, 597 and 600–608. Supply AH=0 and AL=0 for a subsequent access to A. Provide one hash entry and one circular buffer. Replace the two mapping calls with the buffer address, omit segment setup and translate returns and outgoing branches to stop markers. With one buffer, a miss or a clean match in `NEWDSK` permits rebuilding. The harness stops before freeing a buffer, rebuilding a BPB or handling an error.

The three excerpts are tested independently. The verifier supplies synthetic registers and memory between them. It does not execute the ROM, the timer dispatch, the complete disk driver or the original linked kernel.
