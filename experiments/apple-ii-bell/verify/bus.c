// Read a prepared 64 KiB memory image. Log only cycles that select $C030.
#include <stdio.h>
#include <stdlib.h>
#define CHIPS_IMPL
#include "m6502.h"

int main(int argc, char **argv) {
    static uint8_t mem[65536];
    if (argc != 3 || fread(mem, 1, sizeof mem, stdin) != sizeof mem) return 1;
    uint16_t start = strtoul(argv[1], NULL, 16);
    uint16_t stop = strtoul(argv[2], NULL, 16);
    m6502_t cpu;
    m6502_init(&cpu, &(m6502_desc_t){0});
    m6502_set_pc(&cpu, start);
    m6502_set_a(&cpu, 0x87);
    m6502_set_x(&cpu, 0);
    m6502_set_s(&cpu, 0xfd);
    m6502_set_p(&cpu, 0);
    mem[0x1fe] = 0xff;  // An outer RTS resumes at $0200.
    mem[0x1ff] = 0x01;
    uint64_t pins = M6502_SYNC | M6502_RW;
    M6502_SET_ADDR(pins, start);
    for (int cycle = 1; cycle <= 200000; cycle++) {
        uint16_t addr = M6502_GET_ADDR(pins);
        if (pins & M6502_SYNC) {
            // At CONVERT's BEQ either exit must stop the trial immediately.
            if (start == 0x498c && (addr == 0x4989 || addr == 0x499e) && addr != stop)
                return 2;
            if (addr == stop) {
                printf("exit %04X %d\n", addr, !!(m6502_p(&cpu) & M6502_ZF));
                return 0;
            }
        }
        if (addr == 0xc030) {
            printf("%d %c\n", cycle, (pins & M6502_RW) ? 'R' : 'W');
        }
        if (pins & M6502_RW) {
            M6502_SET_DATA(pins, mem[addr]);
        } else {
            mem[addr] = M6502_GET_DATA(pins);
        }
        pins = m6502_tick(&cpu, pins);
    }
    return 3;
}
