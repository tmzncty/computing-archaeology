"""Run the Monitor and two ProDOS utilities on a cycle-stepped 6502."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
model = runpy.run_path(HERE.parent / "bell.py")
ROM = "f34e573b9de203203ac4a8c6cab7ab0f974facf13c40bf6e362fbb92197199f9"
PLUS = "fc3e9d41e9428534a883df5aa10eb55b73ea53d2fcbb3ee4f39bed1b07a82905"
DISK = "b943f8791282bf5c5b690d0d58bba109da12c659582dfba83f51aef3288facbc"
CORE = "b3fc32a01f1f7cdc62f919ccba06cc20c2a333e7ca30c38189e31aa65868d46e"


def checked(path, *hashes):
    data = path.read_bytes()
    if sha256(data).hexdigest() not in hashes:
        raise ValueError(f"unexpected input {path}, see the source map")
    return data


def extract(disk, slot, name):
    # Both files are saplings in block 2 of this particular ProDOS volume.
    start = 2 * 512 + 4 + 39 * slot
    entry = disk[start:start + 39]
    if entry[0] != 0x20 + len(name) or entry[1:1 + len(name)] != name:
        raise ValueError("unexpected directory entry")
    key = int.from_bytes(entry[17:19], "little") * 512
    size = int.from_bytes(entry[21:24], "little")
    data = bytearray()
    for i in range((size + 511) // 512):
        block = disk[key + i] + 256 * disk[key + 256 + i]
        data.extend(disk[block * 512:(block + 1) * 512])
    return data[:size]


def run(binary, name, data, base, entry, expected, stop=0x0200, zero=1):
    mem = bytearray(65536)
    mem[base:base + len(data)] = data
    result = subprocess.run([binary, f"{entry:x}", f"{stop:x}"], input=mem,
                            stdout=subprocess.PIPE, check=True)
    *lines, exit_state = result.stdout.decode().splitlines()
    if exit_state != f"exit {stop:04X} {zero}":
        raise RuntimeError(f"{name} {exit_state}")
    actual = [(int(c), op) for c, op in (s.split() for s in lines)]
    if actual != expected:
        raise RuntimeError(f"{name} trace mismatch, got {actual[:4]} ... {actual[-2:]}")
    print(f"{name:16} {len(actual):3} accesses, PC=${stop:04X}, Z={zero}")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("disk", type=Path)
    parser.add_argument("header", type=Path)
    args = parser.parse_args()
    rom = checked(args.rom, ROM, PLUS)
    disk = checked(args.disk, DISK)
    filer = extract(disk, 3, b"FILER.SYSTEM")
    convert = extract(disk, 4, b"CONVERT")
    cases = model["cases"]()
    with TemporaryDirectory() as folder:
        path = Path(folder)
        (path / "m6502.h").write_bytes(checked(args.header, CORE))
        binary = path / "bus"
        subprocess.run(["cc", "-std=c99", "-I", path, HERE / "bus.c", "-o", binary], check=True)
        run(binary, "Monitor", rom, 0xD000, 0xFBD9, cases["Monitor"])
        run(binary, "FILER.SYSTEM", filer, 0x2000, 0x78C0, cases["FILER.SYSTEM"])
        run(binary, "CONVERT", convert, 0x2000, 0x3B8B, cases["CONVERT"])
        # Start after key input with A=$87, carry clear. BCS, CMP, BNE, JSR.
        run(binary, "CONVERT caller", convert, 0x2000, 0x498C,
            [(cycle + 13, op) for cycle, op in cases["CONVERT"]], stop=0x4989)
        muted = convert.copy()
        muted[0x1B8B] = 0x60  # RTS
        run(binary, "Return only", muted, 0x2000, 0x498C, [], stop=0x499E, zero=0)
        muted[0x1B8B:0x1B8E] = bytes([0xA9, 0, 0x60])  # LDA #0, RTS
        run(binary, "Return zero", muted, 0x2000, 0x498C, [], stop=0x4989)

        # Counterfactuals on private copies. X stays zero throughout the routine.
        indexed = convert.copy()
        indexed[0x3B95 - 0x2000] = indexed[0x3B9D - 0x2000] = 0x9D
        run(binary, "Indexed trial", indexed, 0x2000, 0x3B8B, cases["Indexed trial"])
        manual = filer.copy()
        manual[0x78CA - 0x2000] = manual[0x78D2 - 0x2000] = 0x8D
        manual[0x78CE - 0x2000] = 0x20
        run(binary, "Manual model", manual, 0x2000, 0x78C0, cases["Manual model"])


if __name__ == "__main__":
    main()
