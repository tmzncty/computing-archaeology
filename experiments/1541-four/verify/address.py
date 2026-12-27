"""Exercise the 1541's ten startup instructions that select a bus address."""

import argparse
from hashlib import sha256
from pathlib import Path
import runpy

from py65.devices.mpu6502 import MPU


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    image = parser.parse_args().rom.read_bytes()
    digest = runpy.run_path(Path(__file__).with_name("trace.py"))["ROMS"]["dos1541"][1]
    if sha256(image).hexdigest() != digest:
        raise ValueError("expected DOS 325302-01 + 901229-05")
    cpu = MPU()
    ram = cpu.memory
    ram[0xc000:] = image
    for port in range(256):
        ram[0x1800] = port
        ram[0x77:0x79] = [0, 0]
        cpu.pc = 0xeb3a
        for _ in range(10):
            cpu.step()
        index = (port >> 5) & 3
        if cpu.pc != 0xeb4b or ram[0x77:0x79] != [0x28 + index, 0x48 + index]:
            raise RuntimeError(f"unexpected address from port value ${port:02X}")
    print("All 256 port samples agree with the four startup addresses")


if __name__ == "__main__":
    main()
