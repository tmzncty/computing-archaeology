# Which floppy sector must the CPU copy?

[Article](../../docs/architecture/why-floppy-dma-stopped-at-64k.md) · [ROM offsets and assembly boundaries](../../docs/references/floppy-dma-boundary-source-map.md)

## Default run

From the repository root use Python 3.11 or later. The default experiment uses only the standard library.

```bash
python experiments/floppy-dma-boundary/dma_boundary.py
```

Move a 512-byte buffer one byte beyond the last safe starting address. The experiment prints the intended last byte and the destination a fixed DMA page would produce **if the BIOS did not stop the request**. Then compare four five-sector reads. Each 09h row is a rejected attempt that transfers no data.

The model follows incrementing byte transfers on AT channel 2, 512-byte sectors on one side of a track, starting sector 1, a working drive and an internal buffer at 06000h. The examples place the caller in a different region of RAM and keep its CPU offset in range. The scratch address is illustrative. The [regression tests](../../tests/test_floppy_dma_boundary.py) sweep all low addresses for five sectors. They check that accepted calls stay in one page each and cover every sector once.

## Optional instruction check

Use a local copy of the [PCjs June 1985 AT ROM](https://www.pcjs.org/machines/pcx86/ibm/5170/rom/bios/1985-06-10/ATBIOS-REV2.json5) or the decoded binary, plus [MSDISK.ASM](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM) from the pinned archive. The verifier reads both locally. It needs GNU binutils with x86 support and Unicorn. Tested with binutils 2.44 and Unicorn 2.1.4.

In an isolated Python environment run

```bash
python -m pip install unicorn==2.1.4
python experiments/floppy-dma-boundary/verify/trace.py \
  /path/to/ATBIOS-REV2.json5 /path/to/MS-DOS/v4.0/src/BIOS/MSDISK.ASM
```

Expect setup statuses 00, 09, 09 and 00. Each subsequent line shows the count and address of each request, including the rejected original. At 1FC00h a five-sector request gives `5@1FC00 2@1FC00 1@06000 2@20200` in both directions. The third sector starts exactly on the next page and still passes through scratch memory.

The script executes the original ROM setup and selected reassembled DOS instructions. The [source map](../../docs/references/floppy-dma-boundary-source-map.md#what-actually-executes) identifies where the harness replaces a call or supplies data. The trace verifies register programming, retry decisions and copies. It cannot measure hardware timing or prove the behavior of other drivers.
