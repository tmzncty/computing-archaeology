"""IBM AT channel 2 and MS-DOS 4.00 floppy retries, one track and 512-byte sectors."""

from typing import NamedTuple


PAGE = 1 << 16
SECTOR = 512
SCRATCH = 0x6000  # Synthetic DOS DISKSECTOR, well outside the example buffers.


class Request(NamedTuple):
    sector: int
    count: int
    address: int


def dma_address(start: int, index: int) -> int:
    """Increment the low address alone. No BIOS guard in this counterfactual."""
    return (start & ~(PAGE - 1)) | ((start + index) & (PAGE - 1))


def rejected(start: int, size: int) -> bool:
    """AT DMA_SETUP adds the programmed count (bytes minus one)."""
    if not 1 <= size <= PAGE:
        raise ValueError("one byte through one page required")
    return start % PAGE + size - 1 >= PAGE


def attempts(start: int, sectors: int) -> list[Request]:
    """Initial BIOS call followed by any retries, with sector IDs starting at 1."""
    if not 1 <= sectors <= 18:
        raise ValueError("model a single track of at most 18 sectors")
    calls = [Request(1, sectors, start)]
    if not rejected(start, sectors * SECTOR):
        return calls
    prefix = (PAGE - start % PAGE) // SECTOR
    if prefix:
        calls.append(Request(1, prefix, start))
    # BUFFER is unconditional after the prefix, even at the next page's first byte.
    calls.append(Request(prefix + 1, 1, SCRATCH))
    tail = sectors - prefix - 1
    if tail:
        calls.append(Request(prefix + 2, tail, start + (prefix + 1) * SECTOR))
    return calls


def main():
    for start in (0x1FE00, 0x1FE01):
        end = start + SECTOR - 1
        result = "09h" if rejected(start, SECTOR) else "fits"
        print(f"{start:05X}..{end:05X}  last address without guard "
              f"{dma_address(start, SECTOR - 1):05X}  BIOS {result}")
    print("Five sectors, including the original attempt")
    for start in (0x1F600, 0x1FB00, 0x1FC00, 0x1FF00):
        print(f"Buffer {start:05X}")
        for sector, count, address in attempts(start, 5):
            action = "09h" if rejected(address, count * SECTOR) else (
                "scratch" if address == SCRATCH else "direct")
            print(f"  ID {sector}  count {count}  DMA {address:05X}  {action}")


if __name__ == "__main__":
    main()
