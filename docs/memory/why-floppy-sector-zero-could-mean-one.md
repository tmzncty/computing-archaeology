# Why floppy sector zero could mean one

In the MS-DOS 4.00 source, `DISKCOPY` asks to read a track starting at zero. Someone left a question beside the instruction. Should that have been **one**? The same doubt appears in the write routine. A third comment accompanies a deliberate subtraction of one for a single-sector read.[^doubt]

Changing that zero to one would move the start of a normal copy **past the first sector**. The reason is in the four bytes the driver steps over. Follow those bytes down to the rotating disk and a second question emerges. When does leaving space between successive sector numbers save time?

[Run the experiment](../../experiments/floppy-sector-order/) · [Follow the listings](../references/floppy-sector-order-source-map.md) · [How DOS identified the disk](why-a-matching-floppy-serial-meant-unknown.md)

## Historical record

### Zero goes in, one comes out

Take a source disk with nine 512-byte sectors on one side of a cylinder. On its path through a valid BIOS Parameter Block, `DISKCOPY` takes the sector count and size from the source. It builds a table with a count followed by pairs of 16-bit words. The first pair holds ID 1 and length 512. The second holds ID 2 and length 512.[^build]

The DOS driver makes a second table. Each entry reserves a byte apiece for cylinder and head, then stores a sector ID and a size code. For 512 bytes the code is 2. The two tables happen to use four bytes per entry, with different meanings.[^pack]

| Index in the read request | Pair supplied by DISKCOPY, hex bytes | Driver entry, hex bytes | Starting ID |
| ---: | --- | --- | ---: |
| 0 | `01 00 00 02` | `– – 01 02` | 1 |
| 1 | `02 00 00 02` | `– – 02 02` | 2 |
| 8 | `09 00 00 02` | `– – 09 02` | 9 |

The count word precedes the pairs. Dashes mark positions skipped by the packing loop. On a read, cylinder and head come from the request. `TRACKIO` doubles the supplied first-sector value twice, adds the result to the table address, skips two bytes and fetches the ID. Zero selects the first entry. One selects the second.[^index]

### A promise that saves eight calls

The source setup sets bit 2 in the device parameter packet. The driver translates that bit into its internal `GOOD_TRACKLAYOUT` flag. The code trusts the caller's description of the layout here.[^flag]

Watch two registers when nine sectors are requested. `CX` controls the loop and `DX` gives the sector count per call.

| Layout flag | CX | DX | Calls to the DOS `DISK` routine |
| --- | ---: | ---: | --- |
| Clear | 9 | 1 | (1, 1), (2, 1), …, (9, 1) |
| Set | 1 | 9 | (1, 9) |

The optimization is a single `XCHG DX,CX`. In the second row the loop reads only the **first** table entry. The next eight IDs have to be obtainable by counting up from that starting ID. A caller cannot use the remaining entries to specify an arbitrary visiting order while claiming this shortcut.[^index]

### What “read track” means at the controller

The DOS entry named `READTRACK` selects BIOS function 2. For an ordinary successful floppy read, DOS supplies the starting sector in the low bits of `CL` and the count in `AL`. The IBM PC AT's September 1985 BIOS listing provides a concrete implementation of that interface.[^rom]

The listing loads `AX=E646h`. The two bytes do different jobs. `46h` is for the direct memory access (DMA) controller. `E6h` is the floppy controller command. In NEC's µPD765 command table its low five bits, `00110`, select **Read Data**. The controller has a separate **Read a Track** command with low bits `00010`.[^command]

Read Data looks for a matching ID. On a multi-sector read it increments the requested number and looks again. Format a Track lets the host supply sector IDs in nonsequential order. So the next ID the controller wants can differ from the next header that passes under the head.[^nec]

The BIOS also has to say how much data to move. For nine sectors at 512 bytes the DMA count register gets `9 × 512 − 1 = 4607`. In a separate step the BIOS sends the controller an end-of-track parameter. The difference becomes visible on a two-sector read starting at ID 3. The DMA count drops to 1023 while the track can still end at ID 9.[^dma]

### CP/M put the spacing in a different place

Digital Research's 1979 *CP/M 2.2 Alteration Guide* describes a BIOS `READ` that attempts one sector. It explains the time needed to load buffers between calls and recommends preserving a standard single-density IBM-compatible version with skew six for exchanging disks. Faster systems could use different tuning.[^cpm]

Here is the guide's standard translation table, split exactly where the sequence changes parity.[^table]

```text
Logical index    0  1  2  3  4  5  6  7  8  9 10 11 12
Requested ID     1  7 13 19 25  5 11 17 23  3  9 15 21

Logical index   13 14 15 16 17 18 19 20 21 22 23 24 25
Requested ID     2  8 14 20 26  6 12 18 24  4 10 16 22
```

The guide describes six sectors being skipped. Count from 1 to 7 on a numerically ordered track. There are **five intervening IDs**. The printed table and the macro both advance by six positions. Repeatedly adding six modulo 26 reaches only 13 positions because the two numbers share a factor of two. The macro computes the cycle length and restarts one position over. That is why 21 is followed by 2.[^macro]

This table specifies which ID software asks for. To locate a file on a preserved disk, an archivist also needs to know whether the image already applied that translation. Applying it twice puts the wrong data in a record even when every sector was read perfectly.

## Engineering reconstruction

Freeze the head over one side. Give each sector one equal time slot, with its header at the start. Begin exactly at the first wanted header. Between independent calls, let software miss one header before it can ask again. A controller continuing the same command can catch the next header.

Keep requests in numerical order and change only the IDs around the spindle.

```text
Position          0 1 2 3 4 5 6 7 8
Ordered track     1 2 3 4 5 6 7 8 9
Interleaved track 1 6 2 7 3 8 4 9 5
```

With separate calls on the ordered track, software misses ID 2 just as it finishes ID 1. The next opportunity to start ID 2 comes at slot 10. On the interleaved track the missed header belongs to ID 6. ID 2 arrives at slot 2, just in time.

One multi-sector command changes the result. It can catch ID 2 immediately on the ordered track. On the interleaved track it still waits through ID 6. The same extra space that protected a slow caller now delays a ready controller.

## Experiment

Run from the repository root with standard Python.

```bash
python experiments/floppy-sector-order/sector_order.py
```

| Nine sectors, one missed start between calls | Ordered track | Interleaved track |
| --- | ---: | ---: |
| Nine separate calls | 81 slots | 17 slots |
| One multi-sector call | 9 slots | 17 slots |

Now hold a 26-sector ring in numerical order and change only the software translation. Each read takes one sector.

| Starts missed between calls | Direct order | CP/M skew six |
| ---: | ---: | ---: |
| 0 | 26 | 152 |
| 1 | 676 | 152 |
| 5 | 676 | 152 |
| 6 | 676 | 776 |

Why 152? There are 24 steps of six slots, one step of seven from 21 to 2 and one final slot to finish the read. Missing six starts costs a full turn on 24 transitions. The extra slot between the odd and even runs saves that one transition.

The [assembly check](../../experiments/floppy-sector-order/#optional-dos-instruction-check) reproduced four table sizes and 24 driver call sequences from selected DOS instructions. The timing tables are synthetic. They omit gaps of unequal length, motor startup, head changes, DMA boundary handling, retries and any initial rotational wait. They establish no particular machine's throughput.

The [next study](../architecture/why-floppy-dma-stopped-at-64k.md) takes the same BIOS count calculation across a 64 KiB memory boundary and follows DOS through the retry.

## What this teaches us

A sector number can be an index, a recorded identifier or a clue to physical position. The question beside that zero in `DISKCOPY` is a useful way into all three. To decide whether interleaving helps, find out who has to ask for the next sector and when that request can be ready.

## Sources

[^doubt]: IBM and Microsoft, MS-DOS 4.00 source preserved by Microsoft, [read](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L955-L975), [write](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L1091-L1111) and [single-sector adjustment](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L1545-L1566).
[^build]: [Source geometry](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L1362-L1370), [setup and count](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L1476-L1492) and [SET_TRACKLAYOUT](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L1701-L1734).
[^pack]: [STORESECTORINFO](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSIOCTL.INC#L307-L328) and [size conversion](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSIOCTL.INC#L783-L806).
[^index]: [READWRITETRACK and TRACKIO](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSIOCTL.INC#L661-L780). Trace `AX` into `SI` and compare the two uses of `LODS`.
[^flag]: [DISKCOPY constants](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.EQU#L105-L119), [packet flags](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/INC/IOCTL.INC#L83-L86), [internal flag](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/INC/MSBDS.INC#L19) and [SETTRACKTABLE](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSIOCTL.INC#L298-L305).
[^rom]: [READTRACK](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSIOCTL.INC#L632-L640), [ROMREAD](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSEQU.INC#L7), [DISK](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1414-L1457) and [FASTSPEED](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1628-L1655). IBM, *Technical Reference*, PC AT, September 1985, [p. 5-97](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=269), scan at minus zero degrees.
[^command]: IBM, same listing, [p. 5-100, lines 406–408](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=272) and [p. 5-104, common read/write/verify path](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=276). NEC Microcomputers, *µPD765 Single/Double Density Floppy Disk Controller*, [command table, p. 8](https://bitsavers.trailing-edge.com/components/nec/_dataSheets/uPD765_Data_Sheet_Dec78.pdf#page=8), Bitsavers.
[^nec]: NEC, same data sheet, [Read Data, p. 12](https://bitsavers.trailing-edge.com/components/nec/_dataSheets/uPD765_Data_Sheet_Dec78.pdf#page=12) and [Read a Track and Format a Track, p. 14](https://bitsavers.trailing-edge.com/components/nec/_dataSheets/uPD765_Data_Sheet_Dec78.pdf#page=14).
[^dma]: IBM, same listing, [DMA setup, p. 5-106](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=278) and [RWV_COM, p. 5-107](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=279). NEC describes terminal count on [p. 12](https://bitsavers.trailing-edge.com/components/nec/_dataSheets/uPD765_Data_Sheet_Dec78.pdf#page=12).
[^cpm]: Digital Research, *CP/M 2.2 Alteration Guide*, 1979, [pp. 19–20, READ and SECTRAN](https://bitsavers.trailing-edge.com/pdf/digitalResearch/cpm/2.2/CPM_2.2_Alteration_Guide_1979.pdf#page=23), Bitsavers.
[^table]: Digital Research, same guide, [p. 32, DISKDEF example and XLT0](https://bitsavers.trailing-edge.com/pdf/digitalResearch/cpm/2.2/CPM_2.2_Alteration_Guide_1979.pdf#page=36) and [p. 45, sample lookup](https://bitsavers.trailing-edge.com/pdf/digitalResearch/cpm/2.2/CPM_2.2_Alteration_Guide_1979.pdf#page=49).
[^macro]: Digital Research, same guide, [pp. 64–65, macro lines 190–223](https://bitsavers.trailing-edge.com/pdf/digitalResearch/cpm/2.2/CPM_2.2_Alteration_Guide_1979.pdf#page=68).
