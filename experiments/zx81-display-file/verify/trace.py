"""Compare the model with ROM routines on a cycle-stepped Z80 core."""

import argparse
import hashlib
from pathlib import Path
import runpy
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
model = runpy.run_path(HERE.parent / "display.py")
HASHES = (
    "dae1906d2ef01acb3fffd0994b0cd5d551b5b354ae6bede0f16c6fb4ee2a2177",
    "14ad84f4243efcd41587ff46ab932d11087043e8d455a1ed2a227b9657828dfa",
)
HEADER = "6ca70ffd91b1bdbaf00f7a41e7092b326145fd1c95dcdd7bb01183370de734f3"


def checked(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected input {path}, see the source map")
    return data


def compare(binary, rom, top):
    result = subprocess.run([binary, f"{top:x}"], input=rom, stdout=subprocess.PIPE, check=True)
    output = iter(result.stdout.decode().splitlines())
    times = []
    for label, rows, cost in model["trials"](top):
        if cost is not None:
            tag, ticks, inserts, copies = next(output).split()
            if (tag, int(inserts), int(copies)) != ("CLS", cost.inserts, cost.copied):
                raise RuntimeError(f"{label} insertion or LDDR mismatch")
            times.append(int(ticks))
        contents, *counts = next(output).split()
        if bytes.fromhex(contents) != model["encode"](rows):
            raise RuntimeError(f"{label} display bytes differ")
        lines, chars, halts, idle, period = model["scan"](rows)
        if list(map(int, counts)) != [lines, chars, halts, idle, period, period]:
            raise RuntimeError(f"{label} scan mismatch {counts}")
    if next(output, None) is not None:
        raise RuntimeError("unexpected extra trial")
    print(f"RAMTOP ${top:04X}  bytes and scans agree, CLS T-states {times}")
    return times


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("standard", type=Path)
    parser.add_argument("improved", type=Path)
    parser.add_argument("header", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / "z80.h").write_bytes(checked(args.header, HEADER))
        binary = path / "video"
        subprocess.run(["cc", "-std=c11", "-O2", "-I", path, HERE / "video.c",
                        "-o", binary], check=True)
        for file, digest in zip((args.standard, args.improved), HASHES):
            print(file.name)
            rom = checked(file, digest)
            for top in (0x4400, 0x4CFF, 0x4D00, 0x8000):
                compare(binary, rom, top)


if __name__ == "__main__":
    main()
