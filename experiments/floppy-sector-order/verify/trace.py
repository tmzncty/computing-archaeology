"""Reassemble DOS track table construction and record calls at the DISK boundary."""

import argparse
import hashlib
from pathlib import Path
import runpy
import struct
import subprocess
import tempfile

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_INTR, UC_MODE_16
from unicorn.x86_const import (
    UC_X86_REG_AX, UC_X86_REG_BX, UC_X86_REG_CX, UC_X86_REG_DI, UC_X86_REG_IP,
    UC_X86_REG_SI, UC_X86_REG_SP,
)


track_io = runpy.run_path(Path(__file__).resolve().parents[1] / "sector_order.py")["track_io"]


def source(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"{path} differs from the pinned MS-DOS 4.00 archive")
    lines = data.split(b"\n")

    def excerpt(first, last):
        return "\n".join(" ".join(line.split(b";")[0].decode("ascii").upper().split())
                         for line in lines[first - 1:last]) + "\n"

    return excerpt


def assemble(ops):
    with tempfile.TemporaryDirectory() as tmp:
        obj, binary = Path(tmp) / "part.o", Path(tmp) / "part.bin"
        subprocess.run(["as", "--32", "-o", obj], check=True, text=True,
                       input=".intel_syntax noprefix\n.code16\n" + ops)
        subprocess.run(["objcopy", "-O", "binary", "-j", ".text", obj, binary], check=True)
        return binary.read_bytes()


def programs(root):
    copy = source(root / "CMD/DISKCOPY/DISKCOPY.ASM",
                  "8fb1d22ca7ef734f0979ec7dc7490068dda535f06a7ca19d1a4909b914b88c84")
    io = source(root / "BIOS/MSIOCTL.INC",
                "4b3fa6bf525515e4d3ac5e7ddc7ca4250baf8c5cf431a565de8e22bd4087964b")
    build = copy(1706, 1731).replace("$$", "").replace("SHORT ", "")
    build = build.replace("END_OF_TRACK", "[0x2000]").replace("BSECTOR_SIZE", "[0x2001]")
    pack = io(317, 328) + "JMP DONE\nSECTORSIZETOSECTORINDEX:\n" + io(792, 798) + "DONE:\n"
    # Supply the removable branch and omit the disk parameter table patch.
    read = io(712, 735) + io(751, 756) + io(763, 774)
    read += "JMP DONE\nSECTORSIZEINDEXTOSECTORSIZE:\n" + io(802, 805) + "DONE:\n"
    read = read.replace("OFFSET TRACKTABLE", "0x4000").replace("[DI].FLAGS", "[DI]")
    read = read.replace("GOOD_TRACKLAYOUT", "8").replace("CS:CURSEC", "CS:[0x2010]")
    read = read.replace("[SECCNT]", "[0x2012]").replace("CALL DISK", "INT 0x60")
    return assemble(build), assemble(pack), assemble(read)


def verify(programs, sectors):
    build, pack, read = programs
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 65536)
    cpu.reg_write(UC_X86_REG_SP, 0xF000)
    cpu.mem_write(0x2000, struct.pack("<BH", sectors, 512))
    calls = []

    def record(uc, number, _):
        if number != 0x60:
            raise RuntimeError(f"unexpected interrupt {number}")
        calls.append((uc.mem_read(0x2010, 1)[0], uc.reg_read(UC_X86_REG_AX) & 255))

    cpu.hook_add(UC_HOOK_INTR, record)

    def execute(address, code):
        cpu.mem_write(address, code)
        end = address + len(code)
        cpu.emu_start(address, end, count=2000)
        if cpu.reg_read(UC_X86_REG_IP) != end or cpu.reg_read(UC_X86_REG_SP) != 0xF000:
            raise RuntimeError("unexpected execution boundary")

    cpu.reg_write(UC_X86_REG_BX, 0x3000)
    execute(0x1000, build)
    ids = list(range(1, sectors + 1))
    expected = struct.pack("<H", sectors) + b"".join(struct.pack("<HH", i, 512) for i in ids)
    if cpu.mem_read(0x3000, len(expected)) != expected:
        raise RuntimeError("unexpected DISKCOPY table")
    cpu.reg_write(UC_X86_REG_SI, 0x3002)
    cpu.reg_write(UC_X86_REG_DI, 0x4000)
    cpu.reg_write(UC_X86_REG_CX, sectors)
    execute(0x1200, pack)
    if cpu.mem_read(0x4000, sectors * 4) != b"".join(bytes([0, 0, i, 2]) for i in ids):
        raise RuntimeError("unexpected packed table")

    for first, count in [(0, sectors), (1, sectors - 1), (sectors - 1, 1)]:
        for good in (False, True):
            calls.clear()
            cpu.mem_write(0x2020, struct.pack("<H", 8 if good else 0))
            cpu.reg_write(UC_X86_REG_DI, 0x2020)
            cpu.reg_write(UC_X86_REG_AX, first)
            cpu.reg_write(UC_X86_REG_CX, count)
            cpu.reg_write(UC_X86_REG_BX, 0x5000)
            execute(0x1400, read)
            if calls != track_io(ids, first, count, good):
                raise RuntimeError(f"unexpected calls for {sectors}, {first}, {count}, {good}: {calls}")
            if first == 0:
                print(f"{sectors} sectors, good={good}: {len(calls)} call(s), first {calls[0]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src", type=Path, help="local MS-DOS/v4.0/src")
    code = programs(parser.parse_args().src)
    for size in (8, 9, 15, 18):
        verify(code, size)
    print("4 table pairs and 24 driver request traces match")
