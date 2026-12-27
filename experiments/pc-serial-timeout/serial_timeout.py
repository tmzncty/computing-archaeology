"""Model one INT 14h send with stable UART status inputs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Result:
    stalled_at: str
    ah: int
    data_written: bool

    @property
    def timeout_bit(self) -> bool:
        return bool(self.ah & 0x80)


def send(revision: str, msr: int, lsr: int) -> Result:
    """Collapse each polling loop to one test because its input is constant."""
    if revision not in ("April", "October"):
        raise ValueError("expected April or October 1981")
    if not (msr & 0x20):  # data set ready
        return Result("DSR", 0x50 if revision == "April" else 0x80, False)
    if not (msr & 0x10):  # clear to send
        return Result("CTS", 0x80, False)
    if not (lsr & 0x20):  # transmit holding register empty
        return Result("THRE", 0x80, False)
    return Result("-", 0, True)  # E7E2 restores AL only. AH is still zero.


if __name__ == "__main__":
    print("1981     MSR LSR  stalled  AH  bit7  data write")
    for revision in ("April", "October"):
        for msr, lsr in [(0x10, 0x60), (0x20, 0x60), (0x30, 0x00), (0x30, 0x60)]:
            result = send(revision, msr, lsr)
            print(f"{revision:7}  {msr:02X}  {lsr:02X}   {result.stalled_at:4}    "
                  f"{result.ah:02X}    {int(result.timeout_bit)}   "
                  f"{'yes' if result.data_written else 'no'}")
