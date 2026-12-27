"""A Commodore directory stream and the C64 BASIC reader that consumes it."""

from dataclasses import dataclass

# Directory metadata from the 1540024-02 image. No file contents are needed.
DEMO = (
    (13, "HOW TO USE"), (5, "HOW PART TWO"), (4, "VIC-20 WEDGE"),
    (1, "C-64 WEDGE"), (4, "DOS 5.1"), (11, "COPY/ALL"),
    (9, "PRINTER TEST"), (4, "DISK ADDR CHANGE"), (4, "DIR"),
    (6, "VIEW BAM"), (4, "CHECK DISK"), (14, "DISPLAY T&S"),
    (9, "PERFORMANCE TEST"), (5, "SEQUENTIAL FILE"), (13, "RANDOM FILE"),
)
BASE = 0x0801


def word(n):
    return n.to_bytes(2, "little")


def record(number, text):
    return b"\x01\x01" + word(number) + text + b"\0"


def directory(entries=DEMO, free=558):
    """Model this disk's header and ordinary closed, unlocked PRG entries."""
    header = record(0, b'\x12"1541TEST/DEMO   " ZX 2A')
    result = bytearray(word(0x0401) + header)
    for blocks, name in entries:
        if not 0 <= blocks <= 664 or not 1 <= len(name) <= 16:
            raise ValueError("expected a 1541 block count and 1 to 16 name characters")
        # LIST supplies the decimal digits and one space before the line text.
        quoted = f'"{name}"'.ljust(18)
        text = " " * (4 - len(str(blocks))) + quoted + " PRG"
        result.extend(record(blocks, text.ljust(27).encode("ascii")))
    result.extend(record(free, b"BLOCKS FREE.".ljust(25)) + word(0))
    return bytes(result)


def pages(stream):
    return [stream[i:i + 256] for i in range(0, len(stream), 256)]


def relink(stream, base=BASE):
    """Normal LOAD consumes the address, then BASIC rebuilds links in RAM."""
    ram = bytearray(stream[2:])
    offset = 0
    while ram[offset + 1]:
        # LNKPRG starts testing at offset 5, past the first text byte.
        following = ram.index(0, offset + 5) + 1
        ram[offset:offset + 2] = word(base + following)
        offset = following
    return bytes(ram)


@dataclass(frozen=True)
class Line:
    address: int
    number: int
    text: bytes


def lines(ram, base=BASE):
    """Follow BASIC links within the loaded slice of memory."""
    offset = 0
    while ram[offset + 1]:
        following = int.from_bytes(ram[offset:offset + 2], "little") - base
        if not offset + 5 < following <= len(ram) - 2 or ram[following - 1]:
            raise ValueError("invalid BASIC link")
        number = int.from_bytes(ram[offset + 2:offset + 4], "little")
        yield Line(base + offset, number, ram[offset + 4:following - 1])
        offset = following


def listing(ram, low=0, high=65535):
    """Emulate FNDLIN's lower bound and LIST's separate upper bound."""
    output = bytearray()
    started = False
    for line in lines(ram):
        if not started and line.number < low:
            continue
        started = True
        output.append(13)  # CRDO precedes the end-of-range comparison.
        if line.number > high:
            break
        output.extend(str(line.number).encode("ascii") + b" " + line.text)
    return bytes(output)


def main():
    raw = directory()
    ram = relink(raw)
    print(f"{len(raw)} bytes from drive, buffer fills {list(map(len, pages(raw)))}")
    print("First six stream bytes  ", raw[:6].hex(" "))
    print("First six bytes at $0801", ram[:6].hex(" "))
    print("File sizes in directory order", [n for n, _ in DEMO])
    for number in (4, 13, 14):
        text = listing(ram, number, number)
        print(f"\nLIST {number}")
        for row in text.split(b"\r"):
            if row:
                print(row.decode("ascii").rstrip())
        if text == b"\r":
            print("(one carriage return only)")


if __name__ == "__main__":
    main()
