"""Compare three reassembled MS-DOS 4.00 excerpts to the portable model."""

import argparse
import hashlib
from itertools import product
from pathlib import Path
import runpy
import struct
import subprocess
import tempfile

from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
from unicorn.x86_const import (
    UC_X86_REG_AX, UC_X86_REG_BX, UC_X86_REG_CX, UC_X86_REG_DI,
    UC_X86_REG_DX, UC_X86_REG_IP, UC_X86_REG_SI, UC_X86_REG_SP,
)


MODEL = runpy.run_path(Path(__file__).resolve().parents[1] / "media_check.py")
COPY = "CMD/DISKCOPY/DISKCOPY.ASM"
DRIVER = "BIOS/MS96TPI.INC"
FAT = "DOS/FAT.ASM"
DIGESTS = {
    COPY: "8fb1d22ca7ef734f0979ec7dc7490068dda535f06a7ca19d1a4909b914b88c84",
    DRIVER: "9ffd389d59ba29b701f9672e9834e201bb03554a0dc25339aac47c548fe6760c",
    FAT: "3953d525b3bc04466f769b6de3e6c028b83bc7bdeb7babccc3abd1ae958e05f9",
}


def excerpt(root, name, *ranges):
    data = (root / name).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != DIGESTS[name]:
        raise ValueError(f"{name} differs from the pinned archive")
    lines = data.split(b"\n")
    ops = []
    for first, last in ranges:
        for line in lines[first - 1:last]:
            ops.append(" ".join(line.split(b";")[0].decode("ascii").upper().split()))
    return "\n".join(ops) + "\n"


def assemble(source):
    with tempfile.TemporaryDirectory() as tmp:
        obj, binary = Path(tmp) / "part.o", Path(tmp) / "part.bin"
        subprocess.run(["as", "--32", "-o", obj], check=True, text=True,
                       input=".intel_syntax noprefix\n.code16\n" + source)
        subprocess.run(["objcopy", "-O", "binary", "-j", ".text", obj, binary], check=True)
        return binary.read_bytes()


def programs(root):
    # Use a flat segment with synthetic addresses. BX points at the serial field.
    copy = excerpt(root, COPY, (1065, 1073))
    copy = copy.replace("[BX].EXT_BOOT_SERIAL", "[BX]").replace("+WORD", "+2")
    copy = copy.replace("PTR SERIAL+2", "PTR [0x2002]").replace("PTR SERIAL", "PTR [0x2000]")
    driver = excerpt(root, DRIVER, (213, 213), (230, 246))
    driver = driver.replace("BOOT_SERIAL_L", "0x2100").replace("BOOT_SERIAL_H", "0x2102")
    driver = driver.replace("+VOL_SERIAL", "") + "VID_NO_CHANGED:\nCHANGED_DRV:\n"

    # One hash entry at 2200h and one circular buffer at 2300h. Stop at
    # return, clean/missed buffer in NEWDSK, or entry to DISK_CHNG_ERR.
    fat = excerpt(root, FAT, (508, 516), (547, 547), (555, 567), (569, 570),
                  (578, 588), (597, 597), (600, 608))
    fat = fat.replace("CALLRBYT", "0x2000").replace("[DI.DIRTY_COUNT]", "BYTE PTR [DI]")
    fat = fat.replace("INVOKE MAP_ENTRY", "MOV DI,0x2300").replace("INVOKE GETCURHEAD", "MOV DI,0x2300")
    fat = fat.replace("[DI.BUF_ID]", "[DI+4]").replace("[DI.BUF_FLAGS],BUF_DIRTY", "BYTE PTR [DI+5],0x40")
    fat = fat.replace("[DI.BUF_NEXT]", "[DI]").replace("[FIRST_BUFF_ADDR]", "0x2300")
    fat = fat.replace("SIZE BUFFER_HASH_ENTRY", "1").replace("SHORT ", "").replace("RETURN", "JMP KEEP")
    fat += """
OLDDRV:
SKPBUFF:
    MOV DX,1
    JMP DONE
DISK_CHNG_ERR:
    MOV DX,2
    JMP DONE
KEEP:
    MOV DX,0
DONE:
"""
    return assemble(copy), assemble(driver), assemble(fat)


def execute(code, *, ax=0, cx=0, dx=0, di=0, stack=b"", data=b""):
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 65536)
    cpu.mem_write(0x1000, code)
    if data:
        cpu.mem_write(0x2000, data)
    if stack:
        cpu.mem_write(0x8000 - len(stack), stack)
    for reg, val in [(UC_X86_REG_AX, ax), (UC_X86_REG_BX, 0x2100), (UC_X86_REG_CX, cx),
                     (UC_X86_REG_DX, dx), (UC_X86_REG_DI, di), (UC_X86_REG_SI, 0xCAFE),
                     (UC_X86_REG_SP, 0x8000 - len(stack))]:
        cpu.reg_write(reg, val)
    end = 0x1000 + len(code)
    cpu.emu_start(0x1000, end, count=100)
    if cpu.reg_read(UC_X86_REG_IP) != end or cpu.reg_read(UC_X86_REG_SP) != 0x8000:
        raise RuntimeError("unexpected execution boundary")
    return cpu


def verify(root):
    copy, driver, fat = programs(root)
    serials = []
    for t in MODEL["TIMES"]:
        date = struct.pack("<BBH", t.day, t.month, t.year)
        cpu = execute(copy, stack=date, cx=256*t.hour + t.minute, dx=256*t.second + t.microsecond//10000)
        result = int.from_bytes(cpu.mem_read(0x2100, 4), "little")
        if result != MODEL["copy_serial"](t) or cpu.mem_read(0x2000, 4) != cpu.mem_read(0x2100, 4):
            raise RuntimeError(f"serial mismatch for {t}")
        print(f"{t} -> {result:08X}")
        serials.append(result)

    saved, current = serials
    for value in (current, current ^ 1, current ^ 0x10000):
        data = struct.pack("<I252xI", saved, value)
        si = execute(driver, data=data, di=0x2000).reg_read(UC_X86_REG_SI)
        status, _ = MODEL["driver"](saved, value, active=True)
        if si != status & 0xFFFF:
            raise RuntimeError(f"SI mismatch for {value:08X}")
        print(f"{value:08X} -> SI={si:04X}")

    for status, unit, dirty in product(MODEL["Media"], ("A", "B"), (False, True)):
        data = struct.pack("<B511xB255xH2xBB", status & 255, dirty, 0x2300, unit == "B", dirty << 6)
        cpu = execute(fat, data=data, di=0x2200, cx=1)
        decision = ("keep", "rebuild", "disk change error")[cpu.reg_read(UC_X86_REG_DX)]
        if decision != MODEL["kernel"](status, "A", [MODEL["Buffer"](unit, dirty)]):
            raise RuntimeError(f"kernel mismatch for {status.name}, {unit}, dirty={dirty}")
    print("12 kernel branches agree with the model")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src", type=Path, help="local MS-DOS/v4.0/src")
    verify(parser.parse_args().src)
