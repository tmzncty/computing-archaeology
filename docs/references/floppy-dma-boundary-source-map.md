# Following a floppy DMA boundary through the AT ROM and MS-DOS

[Article](../architecture/why-floppy-dma-stopped-at-64k.md) · [Experiment](../../experiments/floppy-dma-boundary/)

## Check the division of labor

Intel's *Microsystem Components Handbook*, 1985, vol. 1, gives the [8237A family register behavior, pp. 2-62–63](https://bitsavers.trailing-edge.com/components/intel/_dataBooks/1985_Intel_Microsystem_Components_Handbook_Volume_1.pdf#page=82). Use the **current** address and count descriptions for a running transfer. The system designer determines which address lines that counter supplies.

IBM's September 1985 PC AT *Technical Reference* shows [byte channels on p. 1-9](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=25) and [word channels and the explicit page rule on p. 1-10](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=26). Check [p. 1-37](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=53) for the 74LS612. The board diagram assigns eight page bits to byte DMA. This diskette routine masks its page value to four bits before writing port 81h. The test uses ordinary addresses below 1 MiB. The board's full address capability cannot be inferred from the register values this particular caller emits.

For comparison, IBM's August 1981 *Personal Computer Technical Reference* shows the earlier [caller on A-34](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=227), [page programming on A-38](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=231) and [final addition on A-39](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=232). Compare the branch before the motor sequence there with the AT's branch before `NEC_INIT`. The instruction verifier uses only the AT image.

## Match the AT listing to a linked ROM

PCjs identifies [ATBIOS-REV2](https://www.pcjs.org/machines/pcx86/ibm/5170/rom/) as the June 10, 1985 image. Use the [width-8 JSON5 dump](https://www.pcjs.org/machines/pcx86/ibm/5170/rom/bios/1985-06-10/ATBIOS-REV2.json5) or its decoded 65,536 bytes. The SHA-256 of the bytes is `6fb653b58e678cb69b0f943a105c6c803b18a6db23d13c0abccec5b66c6ee652`. The date at offset FFF5h is `06/10/85`. The verifier maps the image at physical F0000h.

These are offsets in the DISKETTE assembly listing and in the linked image, respectively. For these routines the difference is 20E3h. The linked calls use relative displacements. Read their destinations before comparing them to relocatable listing operands.

| Printed AT reference | Listing offset | Offset in F000h | Check |
| --- | --- | --- | --- |
| [5-100](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=272) | 00F9h, 0100h | 21DCh, 21E3h | AX holds E646h for a read or C54Ah for a write. |
| [5-104](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=276) | 0375h–037Ch | 2458h–245Fh | Save AX, call setup, restore AX and branch on carry. The error destination is 2475h. |
| [5-106](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=278) | 0471h | 2554h | Clear the byte flip-flop, output mode and form the address from ES and the saved offset at SS:[BP+2]. |
| [5-106](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=278) | 04B9h–04C6h | 259Ch–25A9h | Add count to address, unmask channel 2 and store 09h at DS:0041h on carry. |
| [5-110](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=282) | 06CCh | 27AFh | `GET_PARM` follows the pointer at physical 0078h to fetch the size code. |

The [status equates on 5-33](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=205) distinguish 08h (DMA overrun) from 09h (boundary). [Page 5-98](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=270) describes the interrupt return and [5-99](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=271) shows status initialization. The verifier observes the status byte and the conditional jump, before the BIOS builds the interrupt return.

## What actually executes

The [verifier](../../experiments/floppy-dma-boundary/verify/trace.py) uses separate emulated CPU states for firmware and DOS. The harness joins the two at a disk request. It checks all eight port writes in order, the branch destination, carry and status. The ROM runs from F000:2458 through the branch at 245Dh. DS is 0040h. The low byte of SI supplies the sector count. A synthetic diskette parameter table has size code 2 at offset 3. No controller command executes.

On a rejected request the harness supplies the original read or write registers to the retry fragment. This substitutes for the [vector installation](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSINIT.ASM#L423-L438), [call through ORIG13](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1799-L1811), [status and drive checks](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1854-L1881) and [function dispatch](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1997-L2011). The source allows an intervening handler. The experiment pairs this DOS code with the specified ROM directly.

Use [MSDISK.ASM](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM) in the archived IBM and Microsoft 4.00 sources. The script verifies the complete file after normalizing CRLF to LF. These one-based lines are reassembled with GNU assembler in 16-bit mode.

| Lines | Included behavior and substitutions |
| --- | --- |
| [2011–2045](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L2011-L2045) | Build the frame, form the low address, add 511 and decide whether to skip the prefix. Use the [frame offsets](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1726-L1734) and expand [register macros](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/PUSHPOP.INC#L3-L17) in their listed order. |
| [2101–2154](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L2101-L2154) | Use 2101, 2108–2110, 2120–2121, 2132–2135 and 2137–2154. Supply the successful removable-drive path and omit diagnostics, lookup and fixed-disk logic. Unexpected fall-throughs trap. |
| [2180–2258 and 2262–2264](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L2180-L2265) | Run the buffer and tail paths, then restore registers. Substitute carry-clear return for [CHECK_WRAP on a floppy](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L2288-L2301). Stop before the far return. |
| [2411–2426 and 2430–2440](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L2410-L2441) | Use the word-copy path, replacing the three bytes at `DoubleWordMov` with NOPs as in [non-386 initialization](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSINIT.ASM#L544-L559). Replace lines 2435–2438 with a recording interrupt. Each transfer gets a fresh ROM setup check and a synthetic successful data movement only if accepted. |

All retries use a single side, cylinder zero, starting ID 1 for the original request and a caller segment of 1F00h. This keeps BX from wrapping independently of the DMA boundary. The DOS scratch address 0000:6000 is synthetic. The test checks the caller's bytes, the simulated disk, both adjacent guard bytes and the sequence of transfer addresses, sector IDs and counts. It does not emulate arbitration, actual DMA cycles, disk latency, other errors, format or verify operations.
