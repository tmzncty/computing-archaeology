"""Exercise the IBM ROM clock with two reassembled MS-DOS 4.0 source slices."""

import argparse
import hashlib
from pathlib import Path
import runpy
import struct
import subprocess
import tempfile

from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_INTR
from unicorn.x86_const import (
    UC_X86_REG_AX, UC_X86_REG_CS, UC_X86_REG_DI, UC_X86_REG_EFLAGS,
    UC_X86_REG_IP, UC_X86_REG_SI, UC_X86_REG_SP,
)


EXPERIMENTS = Path(__file__).resolve().parents[2]
# Reuse the serial experiment's PCjs decoder and exact 1981 image identities.
load_image = runpy.run_path(
    EXPERIMENTS / "pc-serial-timeout" / "verify" / "rom_trace.py"
)["load_image"]
SOURCES = {
    "MSCLOCK": (200, 290, "d2bebe57d68dccbb84cc6ccbfa62b692752f92e767b413f34f08a4611be3d84f"),
    "MSDISK": (312, 359, "efde45db7122b597b51c34da774e0e49e0213832ef9e408bb24c428c85c14bd7"),
}
DAYCNT, ACCESSCOUNT, BUFFER = 0x3000, 0x3002, 0x3100
LAST_TICK = 0x1800AF


def assemble(folder, name):
    """Adapt the pinned MASM operand syntax and data layout for GNU as."""
    first, last, expected = SOURCES[name]
    data = (folder / (name + ".ASM")).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"{name}: expected the MS-DOS revision in the source map")
    lines = [".intel_syntax noprefix", ".code16"]
    for line in data.split(b"\n")[first - 1:last]:
        op = " ".join(line.split(b";")[0].decode("ascii").upper().split())
        op = op.replace("1AH", "0x1a").replace("ACCESSMAX", "5")
        op = op.replace("[DI].TIM_LO", "[DI]").replace("[DI].TIM_HI", "[DI+2]")
        op = op.replace("CS:ACCESSCOUNT", f"CS:[{ACCESSCOUNT}]")
        op = op.replace("CS:[DAYCNT]", "WORD PTR CS:[DAYCNT]")
        op = op.replace("INC [DAYCNT]", "INC WORD PTR [DAYCNT]")
        lines.append(op.replace("[DAYCNT]", f"[{DAYCNT}]"))
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
        obj, binary = Path(tmp) / "part.o", Path(tmp) / "part.bin"
        subprocess.run(["as", "--32", "-o", obj], check=True,
                       input="\n".join(lines) + "\n", text=True)
        subprocess.run(["objcopy", "-O", "binary", "-j", ".text", obj, binary], check=True)
        return binary.read_bytes()


def interrupt(cpu, number, user_data):
    if number == 0x1C:
        return  # no user tick callback installed
    entry = {0x08: 0xFEA5, 0x1A: 0xFE6E}[number]
    # Unicorn reports software interrupts after the INT instruction. Supply
    # the real-mode stack frame that the ROM will consume with IRET (SS = 0).
    sp = cpu.reg_read(UC_X86_REG_SP) - 6
    flags = cpu.reg_read(UC_X86_REG_EFLAGS)
    cpu.mem_write(sp, struct.pack("<HHH", cpu.reg_read(UC_X86_REG_IP),
                                 cpu.reg_read(UC_X86_REG_CS), flags & 0xFFFF))
    cpu.reg_write(UC_X86_REG_SP, sp)
    cpu.reg_write(UC_X86_REG_EFLAGS, flags & ~0x300)
    cpu.reg_write(UC_X86_REG_CS, 0xF000)
    cpu.reg_write(UC_X86_REG_IP, entry)


def run(rom, code, first_reader, previous=LAST_TICK):
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 1 << 20)
    cpu.mem_write(0xFE000, rom)
    cpu.hook_add(UC_HOOK_INTR, interrupt)
    cpu.reg_write(UC_X86_REG_SP, 0x8000)
    cpu.mem_write(0x440, b"\x02")  # avoid motor shutoff on this tick
    cpu.mem_write(0x46C, struct.pack("<IB", previous, 0))
    cpu.mem_write(DAYCNT, struct.pack("<H", 100))

    def execute(address, body):
        cpu.mem_write(address, body)
        cpu.reg_write(UC_X86_REG_DI, BUFFER)
        cpu.emu_start(address, address + len(body), count=500)
        if (cpu.reg_read(UC_X86_REG_CS), cpu.reg_read(UC_X86_REG_IP),
                cpu.reg_read(UC_X86_REG_SP)) != (0, address + len(body), 0x8000):
            raise RuntimeError("unexpected execution boundary")

    def clock_packet():
        execute(0x6300, code["MSCLOCK"])
        # The three STOSW writes put the low byte of each word first.
        day, minute, hour, hundredth, second = struct.unpack("<HBBBB", cpu.mem_read(BUFFER, 6))
        return day, f"{hour:02}:{minute:02}:{second:02}.{hundredth:02}"

    before = clock_packet()
    if previous == LAST_TICK and before != (100, "23:59:59.94"):
        raise RuntimeError(f"unexpected last tick: {before}")
    cpu.mem_write(BUFFER, struct.pack("<I", previous))
    execute(0x6000, b"\xcd\x08")  # inject one timer event
    wrapped = previous == LAST_TICK
    if cpu.mem_read(0x46C, 5) != struct.pack("<IB", 0 if wrapped else previous + 1, wrapped):
        raise RuntimeError("unexpected timer state")
    media = "-"
    if first_reader == "disk":
        execute(0x6100, code["MSDISK"])
        media = {0: "unknown", 1: "assume unchanged"}[cpu.reg_read(UC_X86_REG_SI)]
    elif first_reader == "discard":
        cpu.reg_write(UC_X86_REG_AX, 0)
        execute(0x6200, b"\xcd\x1a")
        if cpu.reg_read(UC_X86_REG_AX) & 0xFF != 1:
            raise RuntimeError("expected pending rollover")
    day, time = clock_packet()
    if cpu.mem_read(0x470, 1)[0]:
        raise RuntimeError("uncleared rollover flag")
    return day, time, media


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bios_dir", type=Path, help="MS-DOS/v4.0/src/BIOS")
    parser.add_argument("images", type=Path, nargs="+")
    args = parser.parse_args()
    code = {name: assemble(args.bios_dir, name) for name in SOURCES}
    for path in args.images:
        date, rom = load_image(path)
        for previous, reader, expected in [
            (LAST_TICK, "clock", (101, "00:00:00.00", "-")),
            (LAST_TICK, "disk", (101, "00:00:00.00", "unknown")),
            (LAST_TICK, "discard", (100, "00:00:00.00", "-")),
            (1000, "disk", (100, "00:00:54.98", "assume unchanged")),
        ]:
            result = run(rom, code, reader, previous)
            print(f"{date}  from={previous:7}  first={reader:7}  {result}")
            if result != expected:
                raise RuntimeError(f"expected {expected}")
