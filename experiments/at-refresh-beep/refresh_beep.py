"""Feed port 61h samples to two IBM AT diagnostics. No wall clock or sound."""

from itertools import repeat

MASK = 0x10
MIN_CX = {"June": 0xF8A7, "November": 0xF600}
MAX_CX = 0xF9FD
TRIALS = (1536, 1538, 1539, 1710, 1881, 1882, 2048, 2560, 2561)
PIT_HZ = 1_193_180


def rate_samples(reads):
    """Spread the reads over 256 high/low pairs, starting from low."""
    if not 512 <= reads < 65536:
        raise ValueError("need two samples per pair and no counter wrap")
    for i in range(512):
        width = (i + 1) * reads // 512 - i * reads // 512
        old = MASK if i % 2 else 0
        yield from repeat(old, width - 1)
        yield old ^ MASK


def poll(samples, checkpoint):
    """Return (reads, CX) at the decision point of POST 09h or 11h."""
    pairs = {0x09: 1, 0x11: 256}[checkpoint]
    stream = iter(samples)
    reads = cx = 0
    for _ in range(pairs):
        for wanted in (MASK, 0):
            while True:
                sample = next(stream)
                reads += 1
                cx = (cx - 1) & 0xFFFF
                if sample & MASK == wanted or cx == 0:
                    break
            # Only 09h branches straight to HLT when a loop exhausts CX.
            if checkpoint == 0x09 and cx == 0:
                return reads, cx
    return reads, cx


def verdict(revision, cx):
    return "pass" if MIN_CX[revision] <= cx <= MAX_CX else "beep"


def waitf(cx, ah, samples):
    """Return reads to completion or None if the supplied trace runs out."""
    for reads, sample in enumerate(samples, 1):
        level = sample & MASK
        if level != ah:
            ah = level
            cx = (cx - 1) & 0xFFFF
            if cx == 0:
                return reads
    return None


# (phase, timer 2 divisor while enabled, WAITF calls, CX per call)
SEQUENCE = (
    ("long", 1280, 112, 1035),
    ("minimum gap", None, 1, 1035),
    ("after long", None, 1, 49715),
    ("short", 1208, 18, 1035),
    ("minimum gap", None, 1, 1035),
    ("after short", None, 1, 33144),
    ("before return", None, 1, 33144),
)


def nominal_ms(count):
    return 1000 * count * 18 / PIT_HZ


def main():
    print("POST 11h     CX    June  November")
    for total in TRIALS:
        reads, cx = poll(rate_samples(total), 0x11)
        print(f"{reads:5}      {cx:04X}   {verdict('June', cx):5} {verdict('November', cx)}")

    print("\nOne long and one short, speaker initially off")
    for phase, divisor, calls, count in SEQUENCE:
        tone = f"{PIT_HZ / divisor:.1f} Hz" if divisor else "off"
        print(f"{phase:14} {tone:>9}  {calls:3} x {count:5}  {nominal_ms(calls * count):8.3f} ms")

    reads, cx = poll(repeat(0), 0x09)
    print(f"\nBit 4 held low at POST 09h: {reads} reads, CX={cx:04X}, halt")
    result = waitf(1035, 0, repeat(3, reads))
    print(f"Bit 4 held low during tone: {reads} reads, WAITF",
          "still waiting" if result is None else "finished")


if __name__ == "__main__":
    main()
