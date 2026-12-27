// Run selected ZX81 ROM paths. No frame sync, keyboard or video output.
#include <stdio.h>
#include <stdlib.h>
#define CHIPS_IMPL
#include "z80.h"

static z80_t cpu;
static uint8_t mem[65536];

static unsigned word(unsigned addr) {
    return mem[addr] | mem[addr + 1] << 8;
}

static void put(unsigned addr, unsigned value) {
    mem[addr] = value;
    mem[addr + 1] = value >> 8;
}

static void run(unsigned start, unsigned stop) {
    uint64_t pins = z80_prefetch(&cpu, start);
    unsigned last = 0, lines = 0, chars = 0, halts = 0, idle = 0;
    unsigned inserts = 0, copies = 0, interrupts = 0;
    unsigned shortest = ~0u, longest = 0;
    for (unsigned t = 1; t < 10000000; t++) {
        pins = z80_tick(&cpu, pins);
        unsigned addr = Z80_GET_ADDR(pins);
        // Wire active-low INT to address bit 6.
        pins &= ~Z80_INT;
        if (!(addr & 64)) pins |= Z80_INT;
        if (!(pins & Z80_MREQ)) continue;
        if (pins & Z80_RD) {
            uint8_t data = mem[addr & 0x7fff];
            if (pins & Z80_M1) {
                if (addr == 0x0038 && lines) {
                    // Interrupt entry after the row fetches and IM 1 response.
                    if (t - last != 149) exit(2);
                    interrupts++;
                }
                if (addr == 0x099b) inserts++;
                if (addr == 0x09aa) copies++;  // LDDR re-fetches ED for each byte
                if (addr == stop) {
                    if (start == 0x0a2a) printf("CLS %u %u %u\n", t - 1, inserts, copies);
                    if (lines != interrupts) exit(8);
                    if (lines) printf("%u %u %u %u %u %u\n",
                                      lines, chars, halts, idle, shortest, longest);
                    return;
                }
                if (addr >= 0xc000) {
                    if (pins & Z80_HALT) {
                        // This core re-fetches the HALT opcode while halted.
                        if (lines) idle++;
                        if (data != 0x76) exit(5);
                    } else {
                        // B=25 is the initial delimiter, outside the text area.
                        if (addr == cpu.hl && cpu.b <= 24) {
                            if (lines) {
                                unsigned gap = t - last;
                                if (gap < shortest) shortest = gap;
                                if (gap > longest) longest = gap;
                            }
                            lines++;
                            last = t;
                        }
                        // Model the display hardware presenting a NOP to the CPU.
                        if (!(data & 64)) {
                            if (lines) chars++;
                            data = 0;
                        } else if (data == 0x76) {
                            if (lines) halts++;
                        } else exit(3);
                    }
                }
            }
            Z80_SET_DATA(pins, data);
        } else if (pins & Z80_WR) {
            mem[addr] = Z80_GET_DATA(pins);
        }
    }
    fprintf(stderr, "timeout at %04x from %04x\n", cpu.pc, start);
    exit(4);
}

static void call(unsigned entry) {
    cpu.sp -= 2;
    put(cpu.sp, 0x3000);
    run(entry, 0x3000);
}

static void inspect(void) {
    unsigned base = word(0x400c);
    unsigned end = word(0x4010);
    if (word(0x401c) != end + 3 || mem[0x4022] != 2) exit(7);
    if (end <= base || end > base + 793) exit(6);
    for (unsigned i = base; i < end; i++) printf("%02x", mem[i]);
    printf(" ");
    cpu.hl = base | 0x8000;
    run(0x0281, 0x028b);
}

int main(int argc, char **argv) {
    if (argc != 2 || fread(mem, 1, 8192, stdin) != 8192) return 1;
    z80_init(&cpu);
    put(0x4004, strtoul(argv[1], NULL, 16));
    run(0x03e5, 0x0416);
    call(0x0a2a);
    inspect();
    call(0x0a2a);
    inspect();
    cpu.bc = 31;  // PRINT AT 0,31
    call(0x08f5);
    inspect();
    cpu.a = 0;    // a single space
    call(0x07f5);
    inspect();
    for (int i = 1; i <= 23; i++) {
        call(0x0c0e);
        if (i == 1 || i >= 22) inspect();
    }
    call(0x0a2a);
    inspect();
    cpu.bc = 0;  // probe a nonzero character at the start of a row
    call(0x08f5);
    cpu.a = 0xa6;
    call(0x07f5);
    inspect();
    return 0;
}
