"""Run selected 1985 AT POST paths with synthetic port 61h input."""

import argparse
from itertools import chain, cycle, repeat
from pathlib import Path
import runpy

from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE, UC_HOOK_INSN
from unicorn.x86_const import (
    UC_X86_INS_IN, UC_X86_INS_OUT, UC_X86_REG_AX, UC_X86_REG_CS, UC_X86_REG_CX,
    UC_X86_REG_DS, UC_X86_REG_DX, UC_X86_REG_IP, UC_X86_REG_SP,
)


ROOT = Path(__file__).resolve().parents[2]
model = runpy.run_path(ROOT / "at-refresh-beep/refresh_beep.py")
archive = runpy.run_path(ROOT / "floppy-motor-wait/verify/trace.py")
BASE = 0xF0000


def check(actual, expected):
    if actual != expected:
        raise RuntimeError(f"got {actual!r}, expected {expected!r}")


class Trace:
    def __init__(self, image, shift, samples):
        self.samples = iter(samples)
        self.reads = self.speaker = 0
        self.writes = []
        self.waits = []
        self.waitf = 0x1A36 + shift
        cpu = self.cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        cpu.mem_map(0, 1 << 20)
        cpu.mem_write(BASE, image)
        cpu.reg_write(UC_X86_REG_CS, 0xF000)
        cpu.reg_write(UC_X86_REG_DS, 0x40)
        cpu.reg_write(UC_X86_REG_SP, 0x8000)
        cpu.hook_add(UC_HOOK_INSN, self.read, None, 1, 0, UC_X86_INS_IN)
        cpu.hook_add(UC_HOOK_INSN, self.write, None, 1, 0, UC_X86_INS_OUT)
        cpu.hook_add(UC_HOOK_CODE, self.wait, None, BASE + self.waitf, BASE + self.waitf)

    def read(self, cpu, port, width, data):
        check((port, width), (0x61, 1))
        self.reads += 1
        return next(self.samples) | self.speaker

    def write(self, cpu, port, width, value, data):
        check(width, 1)
        if port == 0x61:
            self.speaker = value = value & 3
        self.writes.append((port, value))

    def wait(self, cpu, address, size, data):
        self.waits.append((self.speaker, cpu.reg_read(UC_X86_REG_CX)))

    def run(self, start, end, alternate=None, limit=500_000):
        if alternate is not None:
            def stop(cpu, address, size, data):
                cpu.emu_stop()
            self.cpu.hook_add(UC_HOOK_CODE, stop, None, BASE + alternate, BASE + alternate)
        self.cpu.emu_start(BASE + start, BASE + end, count=limit)
        return self.cpu.reg_read(UC_X86_REG_IP)


def diagnostics(image, shift, revision):
    for samples in ([16, 0], [0] * 65534 + [16, 0], [0] * 65536, [16] * 65536):
        t = Trace(image, shift, samples)
        reads, cx = model["poll"](samples, 0x09)
        check(t.run(0x0323, 0x0339, 0x0322), 0x0339 if cx else 0x0322)
        check((t.reads, t.cpu.reg_read(UC_X86_REG_CX), t.writes), (reads, cx, [(0x80, 9)]))

    for total in model["TRIALS"]:
        samples = list(model["rate_samples"](total))
        t = Trace(image, shift, samples)
        reads, cx = model["poll"](samples, 0x11)
        decision = model["verdict"](revision, cx)
        check(t.run(0x059F, 0x05CB, 0x05BE), 0x05CB if decision == "pass" else 0x05BE)
        check((t.reads, t.cpu.reg_read(UC_X86_REG_CX), t.writes), (reads, cx, [(0x80, 17)]))
        print(f"{revision:8} {reads} reads  CX={cx:04X}  {decision}")


def alarm(image, shift, total):
    # Continue from checkpoint 11h through the real CALL until the HLT.
    t = Trace(image, shift, chain(model["rate_samples"](total), cycle([16, 0])))
    check(t.run(0x059F, 0x05C4, limit=3_000_000), 0x05C4)
    check(t.cpu.reg_read(UC_X86_REG_DX), 0)
    check(t.cpu.reg_read(UC_X86_REG_SP), 0x8000)
    writes = [(0x80, 17)]
    waits = []
    for _, divisor, calls, count in model["SEQUENCE"]:
        if divisor:
            writes.extend([(0x43, 0xB6), (0x42, divisor & 255), (0x42, divisor >> 8),
                           (0x61, 3), (0x61, 0), (0x61, 0)])
        waits.extend([(3 if divisor else 0, count)] * calls)
    check(t.writes, writes)
    check(t.waits, waits)
    print(f"{total} reads then {len(waits)} WAITF calls, speaker off at HLT")

    # Keep the initial measurement identical, then supply only low samples.
    t = Trace(image, shift, chain(model["rate_samples"](total), repeat(0)))
    ip = t.run(0x059F, 0x05C4)
    if not t.waitf + 1 <= ip <= t.waitf + 7:
        raise RuntimeError(f"expected to be polling, reached {ip:04X}")
    check((t.writes, t.waits), (writes[:5], [(3, 1035)]))
    print(f"Bit held low after test, still polling after {t.reads - total} more reads")


def wait_trials(image, shift):
    for cx, ah, samples in [(2, 0, [0, 16, 16, 0]), (1, 0x20, [0]), (0, 0, [16, 0] * 32768)]:
        t = Trace(image, shift, samples)
        t.cpu.reg_write(UC_X86_REG_CX, cx)
        t.cpu.reg_write(UC_X86_REG_AX, ah << 8)
        check(t.run(t.waitf, t.waitf + 14), t.waitf + 14)
        check(t.reads, model["waitf"](cx, ah, samples))
        check(t.cpu.reg_read(UC_X86_REG_AX), ah << 8)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("june", type=Path)
    parser.add_argument("november", type=Path)
    args = parser.parse_args()
    for path, index, shift, name, failing in [(args.june, 1, 0, "June", 2048),
                                              (args.november, 2, 4, "November", 2561)]:
        rom = archive["load_at"](path, archive["AT_HASHES"][index])
        diagnostics(rom, shift, name)
        wait_trials(rom, shift)
        alarm(rom, shift, failing)
