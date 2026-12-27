# Why a floppy read stopped one byte over 64 KiB

Read one 512-byte sector into memory starting at `1FE00h`. The last byte lands at `1FFFFh`. The IBM PC AT BIOS accepts the buffer. Move the start forward by one byte. The disk, drive, head, sector and transfer length are unchanged. Now the BIOS reports error `09h`.[^at]

The most revealing case comes a little later. Give MS-DOS five sectors to transfer, with the first two ending exactly at `1FFFFh`. **All five sectors fit individually. DOS still copies sector three through a temporary buffer.** We can follow the instructions that do it.[^split]

[Experiment](../../experiments/floppy-dma-boundary/) · [ROM offsets and source map](../references/floppy-dma-boundary-source-map.md) · [Previous study of multi-sector reads](../memory/why-floppy-sector-zero-could-mean-one.md)

## Historical record

### Who supplies the next address?

Direct memory access (DMA) lets the disk controller exchange data with memory without asking the processor to move each byte. For a floppy transfer on the AT, two pieces of hardware supply the memory address.[^board]

```text
System address       A23 ........ A16 | A15 ................ A0
Channel 2 source     DMA page register | 8237A current address
Example                         01h   | FFFFh
```

The AT uses two Intel 8237A-5 controllers. The diskette assignment is channel 2 on the first controller. It moves bytes. Its page register is at I/O port `81h`. The motherboard's I/O map identifies a 74LS612 for the page registers. IBM explicitly says the address cannot increment or decrement across the page boundary.[^board]

Intel gives each channel a 16-bit current address register and a separate 16-bit count register. The address can advance after each transfer. The count runs down. Programming a count of 511 requests 512 transfers. For this channel each transfer is one byte.[^intel]

This makes “the 8237 has a 64K limit” too imprecise. On the **same AT**, channels 5–7 drive address lines A1 through A16 and transfer words. Their windows span 128 KiB, with even addresses required. Channel 4 connects the two controllers. The floppy still uses the byte-wide path.[^board]

### The BIOS programs the channel before it refuses the read

The 1981 IBM PC BIOS listing already shows the address split, the count adjustment and a carry test. Its read/write path records boundary error `09h` and reports zero sectors transferred. The September 1985 AT reference lets us compare that mechanism with the June 10, 1985 AT ROM.[^pc][^at]

In the AT routine `DMA_SETUP`, the BIOS forms the starting address from `ES:BX`. In the examples here that is `16 × ES + BX`, with all addresses below 1 MiB. It writes the low and high bytes of the channel address to port `04h`, the page to `81h` and the two count bytes to `05h`.[^setup]

There are **two different carries**.

1. While forming the start, adding the offset can carry into the page. The BIOS can still adjust the page value before writing it. For example, `1FF0:0100` becomes `20000h`, a perfectly good starting point.
2. After writing the count, the BIOS adds that count to the low 16 bits of the start. A carry now means the requested last byte lies on another page. The routine sets diskette status `09h`. The caller takes the error branch before issuing the controller's read command.[^setup]

Even on this error path the code writes `02h` to port `0Ah` to unmask channel 2. The `MOV` and `OUT` instructions between the addition and the branch preserve the carry. A trace of DMA register writes alone could easily look like the start of a successful read.[^setup][^mask]

### DOS waits for a specific rejection

The archived MS-DOS 4.00 BIOS installs `BLOCK13` on interrupt 13h. On the ordinary floppy path it first calls the handler behind it. Only after an error does it check the status and validate the drive. A source comment explains why testing a single bit was too broad. IBM distinguishes `08h` for DMA overrun from `09h` for a boundary violation. Both have bit 3 set. DOS compares against `09h` before entering this recovery path.[^hook]

For a 512-byte floppy read or write, the handler can issue three smaller operations.[^split][^buffer]

| Part | Address used for disk I/O | CPU work on the payload |
| --- | --- | --- |
| Whole sectors before the boundary, if any | Caller's buffer | None |
| Next sector | DOS's `DISKSECTOR` | Copy 512 bytes |
| Remaining sectors, if any | Caller's buffer beyond that sector | None |

For a write, the CPU first copies the sector into DOS memory. For a read, DOS waits for the smaller read to succeed and then copies the data out. In this source tree the same 512-byte area also names the boot-sector fields used in the [volume identity check](../memory/why-a-matching-floppy-serial-meant-unknown.md).[^buffer]

## Engineering reconstruction

### A page is a physical interval

Let `p` be the low 16 bits of the starting physical address and `n` the requested byte length. For an incrementing byte transfer of 1 through 65,536 bytes, the BIOS test is equivalent to

```text
last offset = p + (n − 1)
fits        = last offset < 65536
```

The subtraction matters. Offset `FFFFh` is still usable. Starting at `1FE01h`, the first 511 bytes fit. Without the guard, the next increment would take the low address from `FFFFh` to `0000h` while the page stayed `01h`. The last byte would go to `10000h`, exactly 65,536 bytes below the intended `20000h`. This wrong destination is a counterfactual derived from the wiring. The BIOS stops the operation.

Changing the spelling of the pointer cannot help. `1F00:0E01` and `1FE0:0001` give the same physical address even though the second offset looks very small.

### The sector that did not straddle anything

For five sectors starting at `1FB00h`, 1,280 bytes remain in the page. Two complete sectors fit. Sector three needs 256 bytes on either side of the boundary. A split between two disk commands cannot divide that one sector into two independently addressable 256-byte sectors. A temporary buffer solves the problem.

Now move the start forward 256 bytes to `1FC00h`.

| Sector | Caller range | DOS retry |
| ---: | --- | --- |
| 1 | `1FC00h–1FDFFh` | First direct call |
| 2 | `1FE00h–1FFFFh` | First direct call |
| 3 | `20000h–201FFh` | Temporary buffer |
| 4 | `20200h–203FFh` | Final direct call |
| 5 | `20400h–205FFh` | Final direct call |

Why copy sector three? The code adds 511 to the low starting address. If that carries, even the first sector needs buffering. Otherwise the shift and subtraction compute how many complete sectors fit. For `FC00h` the result is two. After transferring those two, the floppy branch goes to `BUFFER`. It never asks whether the updated physical address is exactly page-aligned.[^split]

In this aligned example, two direct requests for two and three sectors would also satisfy the hardware. The observed path uses three retries and one CPU copy. A single rule handles both alignments. The source does not establish why the authors left this special case in place.

## Experiment

Run from the repository root.

```bash
python experiments/floppy-dma-boundary/dma_boundary.py
```

The default model prints the one-byte boundary comparison and four five-sector plans. The [tests](../../tests/test_floppy_dma_boundary.py) sweep all 65,536 possible low addresses for five sectors. Exactly 2,559 starts require a retry. Four of them place the boundary between complete sectors. Each plan covers the requested IDs once after excluding the rejected call.

The [optional instruction check](../../experiments/floppy-dma-boundary/#optional-instruction-check) runs the AT ROM setup and its caller's branch. Here are the selected port writes during read setup, in write order within each port.

| ES:BX | Address `04h` | Page `81h` | Count `05h` | Diskette status |
| --- | --- | --- | --- | --- |
| `1F00:0E00` | `00 FE` | `01` | `FF 01` | `00` |
| `1F00:0E01` | `01 FE` | `01` | `FF 01` | `09` |
| `1FE0:0001` | `01 FE` | `01` | `FF 01` | `09` |
| `1FF0:0100` | `00 00` | `02` | `FF 01` | `00` |

For five rejected layouts the verifier then runs selected reassembled DOS instructions in both directions. Each retry goes through the same ROM check. All ten traces matched the model, including the aligned case. The data and the bytes guarding the caller's buffer matched after each simulated transfer.

The verifier supplies synthetic data for accepted requests. A zero in the table means setup passed. No drive spun, and the test cannot establish actual I/O latency, the frequency of awkward buffer placements or how other BIOS versions handled them.

The [motor timing study](how-long-did-ibm-wait-for-a-floppy-motor.md) traces another cost of the same disk request across five IBM ROMs.

## What this teaches us

One extra byte exposes three separate decisions. The board determines which address bits advance together. Firmware turns a possible wrong address into an error before the data command. DOS can absorb that error with a copy. In the aligned case we can even identify the exact 512 bytes the processor moved despite having a legal direct route.

## Sources

[^at]: IBM, *Technical Reference*, PC AT, September 1985, [p. 5-33, status equates](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=205), [p. 5-98, return contract](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=270) and [p. 5-106, DMA setup](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=278). Scan at minus zero degrees.
[^board]: IBM, same reference, [pp. 1-9–10, DMA channels and address generation](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=25), [page ports and boundary rule](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=26) and [p. 1-37, I/O map](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=53).
[^intel]: Intel, *Microsystem Components Handbook*, 1985, vol. 1, [8237A family, p. 2-62, current address and word count](https://bitsavers.trailing-edge.com/components/intel/_dataBooks/1985_Intel_Microsystem_Components_Handbook_Volume_1.pdf#page=82), preserved by Bitsavers.
[^pc]: IBM, *Personal Computer Technical Reference*, first edition, August 1981, [A-34](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=227) and [A-38–39](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=231), minus zero degrees scan.
[^setup]: IBM AT listing, [p. 5-104, lines 873–880](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=276) and [p. 5-106, lines 1038–1088](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=278). See the [source map](../references/floppy-dma-boundary-source-map.md) for the PCjs image and linked ROM offsets.
[^mask]: Intel, same handbook, [p. 2-63, individual channel masks and first/last flip-flop](https://bitsavers.trailing-edge.com/components/intel/_dataBooks/1985_Intel_Microsystem_Components_Handbook_Volume_1.pdf#page=83).
[^hook]: IBM and Microsoft, MS-DOS 4.00 source preserved by Microsoft, [interrupt installation](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSINIT.ASM#L423-L438), [first attempt](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1799-L1811) and [status checks](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1854-L1881).
[^split]: [First-sector test and prefix arithmetic](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L1997-L2051) and [removable drive branch and pointer update](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L2101-L2157).
[^buffer]: [Read, write and tail paths](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L2180-L2265), [MOVE and DOINT](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L2410-L2441) and [DISKSECTOR layout](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSBDATA.INC#L410-L449).
