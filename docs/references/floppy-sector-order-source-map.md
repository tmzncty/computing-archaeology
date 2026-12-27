# From a table offset to a sector header

[Article](../memory/why-floppy-sector-zero-could-mean-one.md) · [Experiment](../../experiments/floppy-sector-order/)

## Reconstruct the DOS request

Use the [IBM and Microsoft 4.00 sources archived by Microsoft](https://github.com/microsoft/MS-DOS/tree/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src). The trace below follows a successful read on removable media. Take one cylinder, one head, a valid table and a buffer that fits within the DMA boundary.

| Boundary | How to check |
| --- | --- |
| Copy program | Compare [the request fields](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L504-L512) to [READ_OP](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L955-L975). The first-sector word receives zero. The [source setup](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L1476-L1492) supplies the count separately. |
| Two uses of “first” | [SET_TRACKLAYOUT](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L1701-L1734) starts the ID at 1. [READWRITETRACK](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSIOCTL.INC#L661-L688) gives the request field to `TRACKIO` as an index. The [packed table](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSIOCTL.INC#L311-L328) omits the leading count word. Its ID byte is at `table + 4 × index + 2`. |
| Which bit gets tested? | Compare [SET_SP_FUNC_DEF](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.EQU#L119) to [TRACKLAYOUT_IS_GOOD](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/INC/IOCTL.INC#L83-L86). Both are 04h. [SETTRACKTABLE](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSIOCTL.INC#L299-L305) maps this to [GOOD_TRACKLAYOUT](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/INC/MSBDS.INC#L19), 08h. |
| Request size | In [TRACKIO](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSIOCTL.INC#L712-L774), follow `CX` to `LOOP` and `DL` to `AL` just before `CALL DISK`. For nine sectors the exchange leaves CX at one. [DISK](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1414-L1457) takes the function from `RFLAG` and puts the ID into the sector field. |

## Read the firmware and the chip manual together

Printed page numbers below refer to IBM's PC AT *Technical Reference*, September 1985, in the minus zero degrees scan. The command decoding uses NEC Microcomputers' µPD765 data sheet in the Bitsavers collection. The comparison does not require a particular controller stepping on every AT.

- [5-97](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=269) gives the sector ranges and BIOS register contract. On [5-100](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=272), find the instruction at offset 00F9h. Use the source operand `0E646H` to distinguish the two command bytes. On [5-104](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=276), look for `DMA_SETUP`, `NEC_INIT` and `RWV_COM`.
- On [5-106](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=278), lines 1063–1078 move the count into AH, clear AL, shift right once, shift left by the sector-size code and decrement. This programs `count × 128 × 2^code − 1`. On [5-107](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=279), the sector ID and end-of-track parameter occupy separate places in the controller command.
- Compare the two opcodes on [NEC p. 8](https://bitsavers.trailing-edge.com/components/nec/_dataSheets/uPD765_Data_Sheet_Dec78.pdf#page=8). Check the search, increment and terminal count descriptions on [p. 12](https://bitsavers.trailing-edge.com/components/nec/_dataSheets/uPD765_Data_Sheet_Dec78.pdf#page=12) and the host-supplied cylinder, head, record and size fields on [p. 14](https://bitsavers.trailing-edge.com/components/nec/_dataSheets/uPD765_Data_Sheet_Dec78.pdf#page=14).

## Test the CP/M reading independently

Digital Research, *CP/M 2.2 Alteration Guide*, copyright 1979, Bitsavers. [Pages 19–20](https://bitsavers.trailing-edge.com/pdf/digitalResearch/cpm/2.2/CPM_2.2_Alteration_Guide_1979.pdf#page=23) give the single-sector interface and rationale for spacing. [Page 32](https://bitsavers.trailing-edge.com/pdf/digitalResearch/cpm/2.2/CPM_2.2_Alteration_Guide_1979.pdf#page=36) prints the two rows of `XLT0` for `DISKDEF 0,1,26,6,1024,243,64,64,2`. Compare with [pp. 64–65](https://bitsavers.trailing-edge.com/pdf/digitalResearch/cpm/2.2/CPM_2.2_Alteration_Guide_1979.pdf#page=68), especially the assignment of `nxtbas` after the first cycle. [Page 45](https://bitsavers.trailing-edge.com/pdf/digitalResearch/cpm/2.2/CPM_2.2_Alteration_Guide_1979.pdf#page=49) shows a byte-table lookup.

The regression test compares all 26 generated IDs with that printed table. The example uses a positive skew. The guide's [omitted or zero setting](https://bitsavers.trailing-edge.com/pdf/digitalResearch/cpm/2.2/CPM_2.2_Alteration_Guide_1979.pdf#page=36) can suppress the table entirely. The model's direct-order comparison explicitly requests IDs 1 through 26. It makes no assumption about how a particular BIOS handles a null table.

## Assembly boundaries

The [verifier](../../experiments/floppy-sector-order/verify/trace.py) checks whole-file SHA-256 digests after normalizing CRLF to LF. It extracts one-based lines from those two files, adapts MASM names and addresses to GNU assembler syntax, and runs three fragments in a flat 16-bit address space.

1. `CMD/DISKCOPY/DISKCOPY.ASM` 1706–1731 builds a table at 3000h from the supplied count and 512-byte size. The verifier checks every pair.
2. `BIOS/MSIOCTL.INC` 317–328 and 792–798 convert pairs to entries at 4000h. The skipped positions start at zero in the harness. It supplies the pointers, count and cleared direction flag.
3. The same file's 712–735, 751–756, 763–774 and 802–805 handle the index, count exchange, table reads and buffer advancement. The harness supplies the internal layout flag, selects the removable path, skips disk parameter patching and substitutes a recording interrupt for `CALL DISK`. It records the ID and low count byte and resumes with registers unchanged.

The firmware, controller and CP/M macro are studied from documents. Only the DOS excerpts execute in the optional verifier. The timing experiment is a separate calculation.
