"""Count accesses to the Apple II speaker switch. No audio or wall clock."""

from itertools import pairwise

CLOCK = 1_023_000
# Bus activity at $C030 only. The operand is $C030 and X is zero.
ACCESS = {"LDA": "R", "STA": "W", "STA,X": "RW"}


def wait(n):
    """Cycles from SEC through RTS for small positive binary inputs."""
    if not 1 <= n <= 255:
        raise ValueError("use a positive byte")
    # For each countdown k, the last BNE costs one less cycle.
    # SEC and RTS add eight. The final outer BNE saves one.
    return 7 + sum(5 * k + 11 for k in range(1, n + 1))


def click(start, delay, instruction):
    """One-based bus cycles after start, including LDA #n, JSR and WAIT."""
    first = start + 2 + 6 + wait(delay) + 4
    return [(first + i, rw) for i, rw in enumerate(ACCESS[instruction])]


def monitor():
    # Enter BELL1 with A=$87. CMP, BNE, LDA, JSR, WAIT, LDY.
    cycle = 2 + 2 + 2 + 6 + wait(64) + 2
    events = []
    for _ in range(192):
        events.extend(click(cycle, 12, "LDA"))
        cycle = events[-1][0] + 2 + 3  # DEY, taken BNE before next click
    return events


def prodos(delay, instruction, reload_length=False):
    cycle = 2 + 4  # LDA #$20, STA absolute
    events = []
    for _ in range(32):
        events.extend(click(cycle, 2, instruction))
        events.extend(click(events[-1][0], delay, instruction))
        cycle = events[-1][0] + 6 + (4 if reload_length else 0) + 3
    return events


def cases():
    return {
        "Monitor": monitor(),
        "Manual model": prodos(32, "STA"),
        "FILER.SYSTEM": prodos(36, "LDA"),
        "CONVERT": prodos(36, "STA", reload_length=True),
        "Indexed trial": prodos(36, "STA,X", reload_length=True),
    }


def gaps(events):
    return [b - a for (a, _), (b, _) in pairwise(events)]


def retry_target(last_result):
    """Model BEQ after the bell. RTS preserves the previous zero flag."""
    return 0x4989 if last_result == 0 else 0x499E


def main():
    print("Bus cycles at $C030, with X=0")
    for op, pattern in ACCESS.items():
        print(f"{op:6} {pattern:2}  final state {'flipped' if len(pattern) % 2 else 'unchanged'}")
    print("\nRoutine        Accesses  First four gaps (cycles)")
    traces = cases()
    for name, events in traces.items():
        print(f"{name:14} {len(events):8}  {gaps(events)[:4]}")
    print("\nDirect accesses only, nominal 1.023 MHz")
    for name, events in traces.items():
        if name == "Indexed trial":
            continue
        a, b = gaps(events)[:2]
        print(f"{name:14} {CLOCK / (a+b):6.1f} Hz   shorter state {100 * min(a,b) / (a+b):5.2f}%")

    print("\nCONVERT after CMP #$8D with A=$87")
    for variant, last in [("Final LENGTH", 0), ("RTS alone", (0x87 - 0x8D) & 255), ("LDA #0, RTS", 0)]:
        print(f"{variant:14} Z={int(last == 0)}  next PC=${retry_target(last):04X}")


if __name__ == "__main__":
    main()
