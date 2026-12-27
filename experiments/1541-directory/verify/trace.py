"""Run two Commodore drive formatters and C64 LOAD/LIST on preserved metadata."""

import argparse
import gzip
from hashlib import sha256
from pathlib import Path
import runpy

from py65.devices.mpu6502 import MPU


model = runpy.run_path(Path(__file__).resolve().parents[1] / "directory.py")
DRIVES = (
    "d1d45afb46fd4e2b48d93ca367b889d75654a3b7acf73044e51f6d880c09369e",
    "326c289c38753323d7e8167897447cf61ef35189d82eb8d75210ece949adda7c",
)
BASIC = "89878cea0a268734696de11c4bae593eaaa506465d2029d619c0e0cbccdfa62d"
KERNAL = "83c60d47047d7beab8e5b7bf6f67f80daa088b7a6a27de0d7e016f6484042721"
DISK = "346744679ffec4dca501ac493134f7b88c6d96752a82399ea6e4279dbd99f36a"


def checked(path, digest):
    data = path.read_bytes()
    if path.suffix == ".gz":
        data = gzip.decompress(data)
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected file {path}, see the source map")
    return data


def metadata(image):
    # Track 18 follows seventeen 21-sector tracks on this standard D64.
    track = 17 * 21 * 256
    bam = image[track:track + 256]
    free = sum(bam[t * 4] for t in range(1, 36) if t != 18)
    entries = []
    link = bam[:2]
    while link[0]:
        start = track + link[1] * 256
        sector = image[start:start + 256]
        entries.extend(sector[i:i + 30] for i in range(2, 256, 32) if sector[i])
        link = sector[:2]
    return bam, entries, free


def run(cpu, start, trap, stop=0x8000):
    cpu.stPushWord(stop - 1)
    cpu.pc = start
    for _ in range(250_000):
        if cpu.pc == stop:
            return
        if trap(cpu.pc):
            cpu.pc = cpu.stPopWord() + 1  # return from a supplied service
        else:
            cpu.step()
    raise RuntimeError(f"execution limit at ${cpu.pc:04X} from ${start:04X}")


def drive(rom, bam, entries, free):
    cpu = MPU()
    m = cpu.memory
    m[0xC000:] = rom
    m[0x0500:0x0600] = bam
    m[0xF9] = 2  # job 2 uses the buffer at $0500
    m[0x2FA], m[0x2FC] = free & 255, free >> 8
    # Output on channel 0 at $0300. Internal read channel 1 at $0402.
    m[0x23C] = 1
    m[0xA8] = 1
    m[0x99:0x9D] = [0, 3, 2, 4]
    records = iter(entries)
    output = bytearray()
    fills = []

    def advance():
        record = next(records, None)
        if record is None:
            m[0x253] = 0xFF  # ENTFND negative, no next entry
        else:
            m[0x402:0x420] = record

    def trap(pc):
        if pc == 0xC4B5:  # FNDFIL, supply next already selected slot
            advance()
            return True
        if pc == 0xED0D:  # DIR10, observe rather than replace
            fills.append(m[0x244] + 1 if m[0x244] else 256)
        return pc in (0xF119, 0xF0DF, 0xD1E2)  # BAM setup/read, channel allocation

    advance()
    run(cpu, 0xC7B7, trap)  # NEWDIR
    run(cpu, 0xDAA7, trap)  # LD20 includes STDIR and the first GETBYT
    output.append(m[0x23E])
    while m[0xF2] != 0x80:  # EOI is attached to the final byte
        if len(output) >= 32 * 146:
            raise RuntimeError("directory exceeded 144 entries")
        run(cpu, 0xED67, trap)  # GETDIR includes refill on pointer wrap
        output.append(cpu.a)
    if fills != list(map(len, model["pages"](output))):
        raise RuntimeError(f"unexpected buffer lengths {fills}")
    return bytes(output)


def host(basic, kernal, stream, command, absolute=False):
    cpu = MPU()
    m = cpu.memory
    m[0xA000:0xC000] = basic
    m[0xE000:] = kernal
    incoming = iter(enumerate(stream))
    output = bytearray()

    def trap(pc):
        if pc == 0xFF9C:
            cpu.x, cpu.y = 0, 8  # MEMBOT
        elif pc == 0xFF99:
            cpu.x, cpu.y = 0, 160  # MEMTOP
        elif pc == 0xFFD2:
            output.append(cpu.a)  # CHROUT, before screen editing
            cpu.p &= ~cpu.CARRY
        elif pc == 0xFFE1:
            cpu.p &= ~cpu.ZERO  # STOP not pressed
        elif pc == 0xEE13:  # ACPTR
            i, cpu.a = next(incoming)
            if i == len(stream) - 1:
                m[0x90] = 64
        elif pc in (0xFFE7, 0xF3D5, 0xED09, 0xEDC7, 0xEDEF, 0xF642):
            cpu.p &= ~cpu.CARRY  # close all, serial open/talk/secondary/untalk/close
        else:
            if pc in (0, 0xA437, 0xE38B):
                raise RuntimeError(f"BASIC error or unexpected jump to ${pc:04X}")
            return False
        return True

    def direct(line, stop):
        cpu.sp = 0xFA
        m[0x200:0x201 + len(line)] = line + b"\0"
        cpu.x, cpu.y = 255, 1  # INLIN result just before the input buffer
        run(cpu, 0xA486, trap, stop)

    for start in (0xFD15, 0xE453, 0xE3BF, 0xA644):
        run(cpu, start, trap)  # vectors, BASIC initialization, empty program
    direct(b'LOAD "$",8' + (b",1" if absolute else b""), 0xA480)
    base = 0x0401 if absolute else 0x0801
    expected = stream[2:] if absolute else model["relink"](stream)
    if next(incoming, None) or bytes(m[base:base + len(expected)]) != expected:
        raise RuntimeError("LOAD placement or BASIC links differ")
    output.clear()
    direct(command, 0xE386)  # stop before READY
    return bytes(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("drive", "drive_ii", "basic", "kernal", "demo"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    bam, entries, free = metadata(checked(args.demo, DISK))
    basic, kernal = checked(args.basic, BASIC), checked(args.kernal, KERNAL)
    for path, digest in zip((args.drive, args.drive_ii), DRIVES):
        rom = checked(path, digest)
        # The shorter prefixes keep the volume's free count, like selected entries.
        for n in (0, 6, 7, 14):
            stream = drive(rom, bam, entries[:n], free)
            if stream != model["directory"](model["DEMO"][:n]):
                raise RuntimeError(f"drive stream differs for {n} entries")
        stream = drive(rom, bam, entries, free)
        if stream != model["directory"]():
            raise RuntimeError("complete demo directory differs")
        print(path.name, "matched 5 streams including the complete 544-byte directory")
        ram = model["relink"](stream)
        for command, bounds in [(b"LIST", ()), (b"LIST 4", (4, 4)), (b"LIST 13", (13, 13)),
                                (b"LIST 14", (14, 14)), (b"LIST 4-13", (4, 13))]:
            result = host(basic, kernal, stream, command)
            if result != model["listing"](ram, *bounds):
                raise RuntimeError(f"LIST bytes differ for {command!r}")
            print(command.decode(), "lines", len(result.splitlines()) - 1)
        # Change one byte of the first file link, leaving both ROMs untouched.
        full = model["listing"](ram)
        header = full[:full.index(b"\r", 1)]
        for offset, expected in [(32, full), (33, header)]:
            altered = bytearray(stream)
            altered[offset] = 0
            if host(basic, kernal, altered, b"LIST") != expected:
                raise RuntimeError(f"unexpected listing with byte {offset} cleared")
        print("First file link $0100 kept all lines, $0001 left only the header")
        if host(basic, kernal, stream, b"LIST", absolute=True):
            raise RuntimeError("unexpected listing after absolute load into screen RAM")
        print("Absolute load matched at $0401, BASIC remained empty")


if __name__ == "__main__":
    main()
