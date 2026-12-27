"""Exercise AT ROM DMA setup and selected MS-DOS 4.00 recovery instructions."""

import argparse
import hashlib
from pathlib import Path
import re
import runpy
import struct
import subprocess
import tempfile

from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_INSN, UC_HOOK_INTR
from unicorn.x86_const import (
    UC_X86_INS_OUT, UC_X86_REG_AX, UC_X86_REG_BP, UC_X86_REG_BX, UC_X86_REG_CS,
    UC_X86_REG_CX, UC_X86_REG_DS, UC_X86_REG_EFLAGS, UC_X86_REG_ES,
    UC_X86_REG_IP, UC_X86_REG_SI, UC_X86_REG_SP,
)


model = runpy.run_path(Path(__file__).resolve().parents[1] / "dma_boundary.py")
Request = model["Request"]
ROM_SHA = "6fb653b58e678cb69b0f943a105c6c803b18a6db23d13c0abccec5b66c6ee652"
DOS_SHA = "efde45db7122b597b51c34da774e0e49e0213832ef9e408bb24c428c85c14bd7"


def load_rom(path):
    data = path.read_bytes()
    if path.suffix.lower() == ".json5":
        text = re.sub(r"//.*", "", data.decode("ascii"))
        data = bytes(int(v, 16) for v in re.findall(r"0x([\da-fA-F]{2})\b", text))
    if hashlib.sha256(data).hexdigest() != ROM_SHA:
        raise ValueError("expected the June 1985 IBM AT image in the source map")
    return data


def rom_setup(rom, es, bx, count, write):
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 1 << 20)
    cpu.mem_write(0xF0000, rom)
    cpu.mem_write(0x78, struct.pack("<HH", 0x600, 0))  # INT 1Eh parameter table
    cpu.mem_write(0x603, b"\x02")  # 512 bytes per sector
    cpu.mem_write(0x7002, struct.pack("<H", bx))
    mode = 0xC54A if write else 0xE646
    for reg, value in [(UC_X86_REG_CS, 0xF000), (UC_X86_REG_DS, 0x40),
                       (UC_X86_REG_ES, es), (UC_X86_REG_BP, 0x7000),
                       (UC_X86_REG_SP, 0x8000), (UC_X86_REG_AX, mode),
                       (UC_X86_REG_SI, count)]:
        cpu.reg_write(reg, value)

    ports = []

    def record(uc, port, width, value, user_data):
        ports.append((port, value))

    cpu.hook_add(UC_HOOK_INSN, record, None, 1, 0, UC_X86_INS_OUT)
    # Run the CALL and the conditional jump in the caller, stopping before
    # either the controller command or the exit code.
    cpu.emu_start(0xF2458, 0xF245D, count=100)
    if cpu.reg_read(UC_X86_REG_IP) != 0x245D or cpu.reg_read(UC_X86_REG_SP) != 0x8000:
        raise RuntimeError("DMA_SETUP did not return normally")
    cpu.emu_start(0xF245D, 0xF2475, count=1)
    start, limit = es * 16 + bx, count * 512 - 1
    low = mode & 255
    expected = [(12, low), (11, low), (4, start & 255), (4, start >> 8 & 255),
                (0x81, start >> 16), (5, limit & 255), (5, limit >> 8), (10, 2)]
    if ports != expected:
        raise RuntimeError(f"port mismatch: {ports}")
    error = model["rejected"](start, limit + 1)
    result = (cpu.reg_read(UC_X86_REG_IP), cpu.reg_read(UC_X86_REG_EFLAGS) & 1,
              cpu.mem_read(0x441, 1)[0])
    if result != ((0x2475, 1, 9) if error else (0x245F, 0, 0)):
        raise RuntimeError(f"unexpected BIOS branch or status: {result}")
    return result[2], ports


def assemble(path):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != DOS_SHA:
        raise ValueError("expected the pinned MSDISK.ASM")
    lines = data.split(b"\n")

    def part(first, last):
        ops = []
        for line in lines[first - 1:last]:
            op = " ".join(line.split(b";")[0].decode("ascii").upper().split())
            macro = re.fullmatch(r"(SAVE|RESTORE)REG <(.*)>", op)
            if macro:
                action = "PUSH " if macro[1] == "SAVE" else "POP "
                ops.extend(action + reg for reg in macro[2].split(","))
                continue
            op = op.replace("BP.OLDAX", "BP+2").replace("BP.OLDDX", "BP+8")
            op = op.replace("OFFSET DISKSECTOR", str(model["SCRATCH"]))
            ops.append(op.replace("ROMWRITE", "3").replace("SHORT ", ""))
        return "\n".join(ops) + "\n"

    # Enter after function dispatch. Select removable media, with no CHS wrap.
    # INT 60h replaces the call through ORIG13. INT 61h catches unexpected paths.
    source = (
        ".intel_syntax noprefix\n.code16\n"
        + part(2011, 2045) + "INT 0x61\n"
        + part(2101, 2101) + part(2108, 2110) + part(2120, 2121) + part(2132, 2135)
        + part(2137, 2154) + "INT 0x61\n"
        + part(2180, 2258) + part(2262, 2264) + "JMP DONE\n"
        + "CHECK_WRAP:\nCLC\nRET\n"
        + "MOVE:\n" + part(2411, 2413) + "NOP\nNOP\nNOP\n" + part(2424, 2426)
        + "DOINT:\n" + part(2430, 2434) + "INT 0x60\n" + part(2439, 2440)
        + "DONE:\n"
    )
    with tempfile.TemporaryDirectory() as tmp:
        obj, binary = Path(tmp) / "part.o", Path(tmp) / "part.bin"
        subprocess.run(["as", "--32", "-o", obj], input=source, text=True, check=True)
        subprocess.run(["objcopy", "-O", "binary", "-j", ".text", obj, binary], check=True)
        return binary.read_bytes()


def trial(rom, code, start, count, write):
    es = 0x1F00  # keep BX in range even for the tail above 20000h
    bx = start - es * 16
    status, _ = rom_setup(rom, es, bx, count, write)
    calls = [Request(1, count, start)]
    if status != 9:
        raise RuntimeError("the retry test requires a rejected initial call")
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 1 << 20)
    cpu.mem_write(0x1000, code)
    cpu.reg_write(UC_X86_REG_SP, 0x9000)
    cpu.reg_write(UC_X86_REG_AX, (0x0300 if write else 0x0200) | count)
    cpu.reg_write(UC_X86_REG_ES, es)
    cpu.reg_write(UC_X86_REG_BX, bx)
    cpu.reg_write(UC_X86_REG_CX, 1)  # cylinder zero, sector one
    payload = bytes((i + i // 512) & 255 for i in range(512 * count))
    disk = bytearray(len(payload) if write else payload)
    cpu.mem_write(start - 1, b"!" + (payload if write else bytes(len(payload))) + b"!")

    def transfer(uc, number, user_data):
        fn, n = divmod(uc.reg_read(UC_X86_REG_AX), 256)
        if number != 0x60 or fn != (3 if write else 2):
            raise RuntimeError("unexpected DOS branch")
        seg, off = uc.reg_read(UC_X86_REG_ES), uc.reg_read(UC_X86_REG_BX)
        sector = uc.reg_read(UC_X86_REG_CX)
        address = 16 * seg + off
        calls.append(Request(sector, n, address))
        if rom_setup(rom, seg, off, n, write)[0]:
            raise RuntimeError("ROM rejected a retry")
        region = slice((sector - 1) * 512, (sector - 1 + n) * 512)
        if write:
            disk[region] = uc.mem_read(address, n * 512)
        else:
            uc.mem_write(address, bytes(disk[region]))
        uc.reg_write(UC_X86_REG_EFLAGS, uc.reg_read(UC_X86_REG_EFLAGS) & ~1)

    cpu.hook_add(UC_HOOK_INTR, transfer)
    end = 0x1000 + len(code)
    cpu.emu_start(0x1000, end, count=1000)
    if cpu.reg_read(UC_X86_REG_IP) != end or cpu.reg_read(UC_X86_REG_SP) != 0x9000:
        raise RuntimeError("unexpected DOS exit")
    if calls != model["attempts"](start, count):
        raise RuntimeError(f"unexpected calls: {calls}")
    if disk != payload or cpu.mem_read(start - 1, len(payload) + 2) != b"!" + payload + b"!":
        raise RuntimeError("payload or guard byte mismatch")
    return calls


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("msdisk", type=Path)
    args = parser.parse_args()
    rom, code = load_rom(args.rom), assemble(args.msdisk)
    for es, bx in [(0x1F00, 0xE00), (0x1F00, 0xE01), (0x1FE0, 1), (0x1FF0, 0x100)]:
        status, ports = rom_setup(rom, es, bx, 1, False)
        writes = " ".join(f"{p:02X}={v:02X}" for p, v in ports)
        print(f"{es:04X}:{bx:04X}  {writes}  status {status:02X}")
    for address, count in [(0x1FE01, 1), (0x1FF00, 5), (0x1FB00, 5), (0x1FC00, 5), (0x1FC00, 3)]:
        for write in (False, True):
            calls = trial(rom, code, address, count, write)
        print(f"{address:05X} read/write OK", " ".join(f"{c.count}@{c.address:05X}" for c in calls))
