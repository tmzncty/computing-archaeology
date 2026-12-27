"""Run the two documented IBM 5150 send routines against fixed port inputs."""

import argparse
import hashlib
from pathlib import Path
import re
import struct

from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_INSN
from unicorn.x86_const import (
    UC_X86_INS_IN, UC_X86_INS_OUT, UC_X86_REG_AX, UC_X86_REG_CS,
    UC_X86_REG_DX, UC_X86_REG_IP, UC_X86_REG_SP, UC_X86_REG_SS,
)


IMAGES = {
    "a259306c47b43e14ef6378d7bdeff67331a2519d363bc36b3f354bc91a6874c8": "1981-04-24",
    "0932d30f91df12761e05bb0229508b4255329990e76264fdc8f1cdc3bf07c0e4": "1981-10-19",
}


def load_image(path):
    data = path.read_bytes()
    if path.suffix.lower() == ".json5":
        # PCjs width-8 dumps have hex byte literals and address comments.
        text = re.sub(r"//.*", "", data.decode("ascii"))
        data = bytes(int(v, 16) for v in re.findall(r"0x([\da-fA-F]{2})\b", text))
    date = IMAGES.get(hashlib.sha256(data).hexdigest())
    if not date:
        raise ValueError(f"{path}: expected a documented 1981 PCjs ROM image")
    return date, data


def run(image, msr, lsr):
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 1 << 20)
    cpu.mem_write(0xFE000, image)
    cpu.mem_write(0x400, struct.pack("<H", 0x3F8))  # COM1 in the BIOS data area
    cpu.reg_write(UC_X86_REG_CS, 0xF000)
    cpu.reg_write(UC_X86_REG_SS, 0)
    cpu.reg_write(UC_X86_REG_SP, 0x8000)
    # Supply an interrupt return frame with a sentinel at 0000:0600.
    cpu.mem_write(0x8000, struct.pack("<HHH", 0x600, 0, 0x202))
    cpu.reg_write(UC_X86_REG_AX, 0x0141)  # send ASCII A
    cpu.reg_write(UC_X86_REG_DX, 0)
    reads = {0x3FE: 0, 0x3FD: 0}
    writes = []

    def read_port(cpu, port, size, user_data):
        reads[port] += 1
        return {0x3FE: msr, 0x3FD: lsr}[port]

    def write_port(cpu, port, size, value, user_data):
        writes.append((port, value))

    cpu.hook_add(UC_HOOK_INSN, read_port, None, 1, 0, UC_X86_INS_IN)
    cpu.hook_add(UC_HOOK_INSN, write_port, None, 1, 0, UC_X86_INS_OUT)
    cpu.emu_start(0xFE739, 0x600, count=300_000)
    if (cpu.reg_read(UC_X86_REG_CS), cpu.reg_read(UC_X86_REG_IP)) != (0, 0x600):
        raise RuntimeError("send routine did not return to the test frame")
    return cpu.reg_read(UC_X86_REG_AX), reads, writes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", type=Path, nargs="+")
    for path in parser.parse_args().images:
        date, image = load_image(path)
        print(f"{date}  MSR LSR  MSR reads  LSR reads  AX    port writes")
        for msr, lsr in [(0x10, 0x60), (0x20, 0x60), (0x30, 0x00), (0x30, 0x60)]:
            ax, reads, writes = run(image, msr, lsr)
            ports = " ".join(f"{p:03X}={v:02X}" for p, v in writes)
            print(f"            {msr:02X}  {lsr:02X}  {reads[0x3FE]:9}  "
                  f"{reads[0x3FD]:9}  {ax:04X}  {ports}")
