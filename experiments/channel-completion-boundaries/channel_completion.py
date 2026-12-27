"""Trace one data-chained write up to the decision to start the next write."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    actor: str
    action: str


def trace(*, unit_check: bool) -> list[Event]:
    """Model channel-visible events, with a possible check at device end."""
    events = [Event("CPU", "START I/O"), Event("channel", "CCW1 starts WRITE A")]
    # Two storage areas supply one 132-byte line. Track each CCW separately.
    remaining_space = 132
    for ccw, count in enumerate((48, 84), start=1):
        if ccw == 2:
            events.append(Event("channel", "CCW2 continues WRITE A (data chain)"))
        transferred = min(count, remaining_space)
        remaining_space -= transferred
        residual = count - transferred
        events.append(Event("channel", f"CCW{ccw} transferred {transferred} bytes"))

    events.append(Event("control unit", f"channel end (CCW2 residual {residual} bytes)"))
    events.append(Event("printer", "print cycle"))
    if unit_check:
        events.append(Event("control unit", "device end + unit check"))
        events.append(Event("channel", "stop chain, CCW3 withheld"))
    else:
        events.append(Event("control unit", "device end"))
        events.append(Event("channel", "CCW3 starts WRITE B (command chain)"))
    return events


if __name__ == "__main__":
    for fault in (False, True):
        print("Late check" if fault else "Normal completion")
        for step, event in enumerate(trace(unit_check=fault), start=1):
            print(f"  {step}  {event.actor:12}  {event.action}")
