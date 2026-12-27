"""Trace motor commands and waits in five PCjs IBM ROM images."""

import argparse
import hashlib
import re
from pathlib import Path
import runpy
import struct

from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE, UC_HOOK_INSN, UC_HOOK_INTR
from unicorn.x86_const import (
    UC_X86_INS_IN, UC_X86_INS_OUT, UC_X86_REG_AX, UC_X86_REG_CS, UC_X86_REG_CX,
    UC_X86_REG_DI, UC_X86_REG_DS, UC_X86_REG_DX, UC_X86_REG_EFLAGS, UC_X86_REG_ES,
    UC_X86_REG_IP, UC_X86_REG_SI, UC_X86_REG_SP,
)


ROOT = Path(__file__).resolve().parents[2]
model = runpy.run_path(ROOT / "floppy-motor-wait/motor_wait.py")
load_pc = runpy.run_path(ROOT / "pc-serial-timeout/verify/rom_trace.py")["load_image"]
AT_HASHES = (
    "74e7b36b4ec0adc5ac3277a887579996c1d2aa755b9892ef3afe7485c10ce04f",
    "6fb653b58e678cb69b0f943a105c6c803b18a6db23d13c0abccec5b66c6ee652",
    "872febf7d7034bfadf72ed1936e06600eca72456b9ded41d15b7a284de20337d",
)


def load_at(path, digest):
    data = path.read_bytes()
    if path.suffix.lower() == ".json5":
        # REV1 and REV3 have symbol annotations after the byte array.
        array = re.sub(r"//.*", "", data.decode("ascii")).split("]", 1)[0]
        data = bytes(int(v, 16) for v in re.findall(r"0x([\da-fA-F]{2})\b", array))
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"{path}: expected the specified AT revision in the source map")
    return data


def machine(image):
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 1 << 20)
    cpu.mem_write((1 << 20) - len(image), image)
    cpu.reg_write(UC_X86_REG_CS, 0xF000)
    cpu.reg_write(UC_X86_REG_DS, 0x40)
    cpu.reg_write(UC_X86_REG_ES, 0x1000)
    cpu.mem_write(0x78, struct.pack("<HH", 0xEFC7, 0xF000))
    commands = []

    def out(uc, port, size, value, _):
        if port == 0x3F2:
            commands.append(value)

    cpu.hook_add(UC_HOOK_INSN, out, None, 1, 0, UC_X86_INS_OUT)
    return cpu, commands


def run(cpu, start, stop):
    # Independent excerpts end before the seek, return, or user tick callback.
    cpu.reg_write(UC_X86_REG_SP, 0x8000)
    cpu.emu_start(0xF0000 + start, 0xF0000 + stop, count=1500000)
    if (cpu.reg_read(UC_X86_REG_CS), cpu.reg_read(UC_X86_REG_IP)) != (0xF000, stop):
        raise RuntimeError(f"failed to reach {stop:04X}")


def pc_trial(image, write, warm):
    cpu, commands = machine(image)
    cpu.mem_write(0x43F, bytes([int(warm)]))
    cpu.reg_write(UC_X86_REG_AX, 0x0301 if write else 0x0201)
    cpu.reg_write(UC_X86_REG_CX, 1)
    loops = 0

    def count(uc, address, size, _):
        nonlocal loops
        loops += 1

    cpu.hook_add(UC_HOOK_CODE, count, None, 0xFED96, 0xFED96)
    run(cpu, 0xEC87, 0xED9E)
    if loops != model["pc_loops"](write, warm) or commands != ([] if warm else [0x1C]):
        raise RuntimeError(f"unexpected PC wait: {commands}, {loops}")
    return loops


def override(cpu, eighths):
    if eighths is not None:
        # Copy the table into writable RAM for a parameter override.
        table = bytearray(cpu.mem_read(0xFEFC7, 11))
        table[10] = eighths
        cpu.mem_write(0x600, bytes(table))
        cpu.mem_write(0x78, struct.pack("<HH", 0x600, 0))


def at84_trial(image, write, eighths):
    cpu, commands = machine(image)
    override(cpu, eighths)
    cpu.mem_write(0x43F, bytes([0x80 if write else 0]))

    def decline(uc, number, _):
        if number != 0x15 or uc.reg_read(UC_X86_REG_AX) != 0x90FD:
            raise RuntimeError("unexpected 1984 hook")
        uc.reg_write(UC_X86_REG_EFLAGS, uc.reg_read(UC_X86_REG_EFLAGS) & ~1)

    cpu.hook_add(UC_HOOK_INTR, decline)
    run(cpu, 0x22FB, 0x2347)
    units = cpu.reg_read(UC_X86_REG_AX) >> 8
    if units != model["at84_units"](write, 8 if eighths is None else eighths) or commands != [0x1C]:
        raise RuntimeError(f"unexpected January 1984 wait: {units}, {commands}")
    return units


def at_trial(image, write=False, warm=False, eighths=None, *, handled=False,
             stopped_during_hook=False, busy=False, november=False):
    cpu, commands = machine(image)
    cpu.mem_write(0x43F, bytes([int(warm)]))
    cpu.mem_write(0x48F, b"\x05\x15")  # established drive A state
    cpu.reg_write(UC_X86_REG_SI, 1)
    override(cpu, eighths)
    hooks, requests = [], []
    samples = 0
    cmos = None

    def select(uc, port, size, value, _):
        nonlocal cmos
        if port == 0x70:
            cmos = value & 0x7F

    def interrupt(uc, number, _):
        ax = uc.reg_read(UC_X86_REG_AX)
        if number == 0x15 and ax == 0x90FD:
            hooks.append(ax)
            if stopped_during_hook:
                uc.mem_write(0x43F, b"\x00")
            carry = handled
        elif number == 0x15 and ax >> 8 == 0x86:
            requests.append((uc.reg_read(UC_X86_REG_CX) << 16) | uc.reg_read(UC_X86_REG_DX))
            carry = busy
        else:
            raise RuntimeError(f"unexpected interrupt {number:02X}, AX={ax:04X}")
        uc.reg_write(UC_X86_REG_EFLAGS, (uc.reg_read(UC_X86_REG_EFLAGS) & ~1) | carry)

    def read(uc, port, size, _):
        nonlocal samples
        if port == 0x71 and november:
            return {0x0D: 0x80, 0x0E: 0, 0x10: 0x20}[cmos]
        if port == 0x3F7:
            return 0  # change indication inactive
        if port == 0x61:
            samples += 1
            return (samples & 1) << 4  # every sample differs, starting high
        raise RuntimeError(f"unexpected input port {port:04X}")

    cpu.hook_add(UC_HOOK_INTR, interrupt)
    cpu.hook_add(UC_HOOK_INSN, select, None, 1, 0, UC_X86_INS_OUT)
    cpu.hook_add(UC_HOOK_INSN, read, None, 1, 0, UC_X86_INS_IN)
    if november:
        run(cpu, 0x223D if write else 0x2231, 0x2598)
    else:
        run(cpu, 0x21E3 if write else 0x21D7, 0x244C)
    wait = model["at_wait"](warm, 8 if eighths is None else eighths, handled=handled,
                            stopped_during_hook=stopped_during_hook, busy=busy)
    motor_writes = [] if warm else [0x1C] * (1 + int(stopped_during_hook))
    expected = (int(wait.hook), [wait.requested_us] if wait.requested_us else [],
                wait.refresh_counts, motor_writes)
    actual = (len(hooks), requests, samples, commands)
    if actual != expected or cpu.mem_read(0x440, 1)[0] != 255:
        raise RuntimeError(f"AT trace {actual}, expected {expected}")
    return actual


def shutdown(image, second_drive):
    cpu, commands = machine(image)
    motors = model["Motors"]()

    def access(drive):
        cpu.reg_write(UC_X86_REG_DI, drive)
        run(cpu, 0x280D, 0x2858)  # TURN_ON for a newly enabled motor
        motors.start(drive)
        if cpu.mem_read(0x440, 1)[0] != motors.count:
            raise RuntimeError("operation count mismatch")
        run(cpu, 0x2703, 0x271C)  # SETUP_END
        motors.finish()
        if cpu.mem_read(0x440, 1)[0] != motors.count:
            raise RuntimeError("completion count mismatch")

    access(0)
    off = []
    for tick in range(1, 330):
        before = len(commands)
        run(cpu, 0x486C, 0x487D)
        if motors.tick():
            off.append(tick)
            expected = [0x0C]
        else:
            expected = []
        if (commands[before:] != expected or cpu.mem_read(0x43F, 1)[0] & 15 != motors.mask
                or cpu.mem_read(0x440, 1)[0] != motors.count):
            raise RuntimeError(f"timer mismatch at tick {tick}")
        if tick == 36 and second_drive:
            access(1)
    return commands, off


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("at", type=Path, nargs=3, help="January 1984, June and November 1985")
    parser.add_argument("pc", type=Path, nargs=2, help="April and October 1981")
    args = parser.parse_args()
    for path, expected in zip(args.pc, ("1981-04-24", "1981-10-19")):
        date, image = load_pc(path)
        if date != expected:
            raise ValueError(f"{path}: expected {expected}")
        print(date, "LOOPs (cold read/write, warm read/write)",
              [pc_trial(image, w, r) for r in (False, True) for w in (False, True)])
    jan, at, nov = [load_at(p, digest) for p, digest in zip(args.at, AT_HASHES)]
    for value in (None, 4, 8, 10):
        print("January 1984", value, "read/write units",
              [at84_trial(jan, w, value) for w in (False, True)])
        for image, later in [(at, False), (nov, True)]:
            print("November 1985" if later else "June 1985", value, "read/write us",
                  [at_trial(image, w, eighths=value, november=later)[1][0] for w in (False, True)])
    for case in [{}, dict(write=True), dict(warm=True), dict(write=True, warm=True),
                 dict(handled=True),
                 dict(handled=True, stopped_during_hook=True), dict(busy=True)]:
        print(case or "cold read", "hook count, us requests, samples, outputs", at_trial(at, **case))
    for second in (False, True):
        commands, off = shutdown(at, second)
        print("3F2h writes", [f"{n:02X}" for n in commands], "off ticks", off)
