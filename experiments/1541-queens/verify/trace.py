"""Assemble queens.s and exercise the drive command interpreter in two ROMs."""

import argparse
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory

from py65.devices.mpu6502 import MPU


HERE = Path(__file__).resolve().parent
model = runpy.run_path(HERE.parent / "queens.py")
PAGE = 0x0500
IDLE = 0xebff


def assemble():
    with TemporaryDirectory() as tmp:
        subprocess.run(["ca65", HERE.parent / "queens.s", "-o", "q.o"],
                       cwd=tmp, check=True)
        subprocess.run(["ld65", "-C", HERE / "drive.cfg", "-Ln", "q.lbl",
                        "q.o", "-o", "q.bin"], cwd=tmp, check=True)
        labels = {}
        for line in (Path(tmp) / "q.lbl").read_text().splitlines():
            _, address, name = line.split()
            labels[name.removeprefix(".")] = int(address, 16)
        return (Path(tmp) / "q.bin").read_bytes(), labels


def check(code, labels, expected, rom=None):
    cpu = MPU()
    cpu.sp = 0xb9
    ram = cpu.memory
    ram[PAGE:PAGE + 256] = [0xa5] * 256
    board = labels["board"]
    result = labels["total"]
    observed = []
    prefixes = []
    returns = []

    def run(entry, stop=0x8000):
        if stop == 0x8000:
            cpu.stPushWord(stop - 1)
        cpu.pc = entry
        for _ in range(150_000):
            pc = cpu.pc
            if pc == stop:
                return
            if pc == PAGE:
                returns.append(cpu.WordAt(0x101 + cpu.sp) + 1)
            elif pc == labels["placed"]:
                prefixes.append(bytes(ram[board:board + cpu.x + 1]))
            elif pc == labels["found"]:
                observed.append(bytes(ram[board:board + 8]))
            cpu.step()
        raise RuntimeError(f"execution limit at ${cpu.pc:04X}")

    def command(payload, stop=IDLE):
        ram[0x200:0x200 + len(payload)] = payload
        ram[0xa3] = len(payload)
        ram[0x83] = ram[0x84] = 15
        run(0xebfc, stop)  # actual JSR PARSXQ in the idle loop
        if stop == IDLE and cpu.sp != 0xb9:
            raise RuntimeError("unbalanced command stack")

    def read_result():
        command(b"M-R" + result.to_bytes(2, "little") + bytes([len(expected)]))
        ram[0x82] = 5  # error channel selected for talking
        stream = bytearray([ram[0x243]])
        while ram[0xf7] != 0x80 and len(stream) <= len(expected):
            run(0xd414)  # GETERC prepares the next outgoing byte
            stream.append(ram[0x243])
        if ram[0xf7] != 0x80 or stream != expected + b"\r":
            raise RuntimeError(f"unexpected M-R reply {stream.hex()}")
        return stream[:-1]

    def verify_search(target):
        if returns != [target] or observed != list(model["reference"]()):
            raise RuntimeError("unexpected return address or solution sequence")
        if prefixes != list(model["search"]()):
            raise RuntimeError("unexpected sequence of partial boards")

    if rom is None:
        ram[PAGE:PAGE + len(code)] = code
        run(PAGE)
        verify_search(0x8000)
        if bytes(ram[result:result + len(expected)]) != expected:
            raise RuntimeError("standalone result differs from model")
        print("Standalone 6502 run agrees with the permutation check and model")
        return

    ram[0xc000:] = rom
    # Command and error channels, unused internal channels, command buffer page.
    ram[0x23a:0x23e] = [0x84, 5, 0xff, 0xff]
    ram[0xab:0xad] = [5, 6]
    ram[0x256] = 0x0f
    ram[0xa4] = 2
    run(0xcb63)  # USRINT installs the ROM jump table
    for offset in range(0, len(code), 32):
        part = code[offset:offset + 32]
        command(b"M-W" + bytes([offset, 5, len(part)]) + part)
    if bytes(ram[PAGE:PAGE + len(code)]) != code:
        raise RuntimeError("upload failed")

    for launch, target in [(b"M-E\x00\x05", IDLE), (b"U3", 0xcb6f)]:
        observed.clear()
        prefixes.clear()
        returns.clear()
        command(launch)
        verify_search(target)
        reply = read_result()
        print(f"  {launch[:3].decode()} returns to ${target:04X}, "
              f"{len(prefixes)} placements, {len(observed)} solutions, "
              f"{len(reply)} bytes + CR")

    # Inspect the operand before the indirect jump. Never run the wrong target.
    command(b"M-E:\x00\x05", stop=0xcb1d)
    if cpu.WordAt(0x6f) != 0x003a:
        raise RuntimeError("unexpected address for extra colon")
    print("  M-E with colon would jump to $003A (stopped before JMP)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, nargs=2, metavar=("DOS1541", "DOS1541II"))
    args = parser.parse_args()
    code, labels = assemble()
    if labels["start"] != PAGE or len(code) != 140:
        raise RuntimeError("unexpected code layout")
    expected = model["report"](p for p in model["search"]() if len(p) == 8)
    print(f"{len(code)} code bytes, {labels['total'] - PAGE - len(code)} spare")
    check(code, labels, expected)
    if args.rom:
        images = runpy.run_path(HERE.parents[1] / "1541-directory/verify/trace.py")
        for path, digest in zip(args.rom, images["DRIVES"]):
            print(path.name)
            check(code, labels, expected, images["checked"](path, digest))
    model["display"](expected)


if __name__ == "__main__":
    main()
