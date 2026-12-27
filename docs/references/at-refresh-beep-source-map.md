# From the refresh test to the speaker command

[Article](../architecture/how-the-at-timed-its-own-error-beep.md) · [Experiment](../../experiments/at-refresh-beep/)

Use the [PCjs IBM 5170 archive](https://www.pcjs.org/machines/pcx86/ibm/5170/rom/) and the [direct image links and SHA-256 values](floppy-motor-source-map.md#locate-the-images) for revisions 2 and 3. The 65,536 decoded bytes start at `F000:0000`. Check the eight bytes at `FFF5` for `06/10/85` or `11/15/85`. All offsets below are hexadecimal in that segment.

## Match the two editions

The September 1985 reference prints the June BIOS. The March 1986 revision prints the November BIOS. Follow the dates in the listing headers. The printed TEST4 addresses are local to that module. Follow the near call at `05C1` to find its linked destination in each ROM.

| Landmark | June offset and printed page | November offset and printed page |
|---|---|---|
| Load 18 into timer 1 | [02A2, 5-40](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=212) | [02A2, 5-32](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=265) |
| Checkpoint 09h | [0323, 5-41](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=213) | [0323, 5-33](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=266) |
| Checkpoint 11h | [059F, 5-45](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=217) | [059F, 5-37](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=270) |
| First comparison | [05B8, 5-46](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=218) | [05B8, 5-38](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=271) |
| `ERR_BEEP`, local 0071 | [19B2, 5-82](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=254) | [19B6, 5-74](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=307) |
| `BEEP`, local 00AF | [19F0, 5-83](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=255) | [19F4, 5-75](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=308) |
| `WAITF`, local 00F5 | [1A36, 5-83](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=255) | [1A3A, 5-75](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_MAR86.pdf#page=308) |

In the range `059F` through `05CA` only three bytes differ. At `05BA–05BB` the little-endian immediate changes from `A7 F8` to `00 F6`. At `05C2` the low byte of the call displacement changes from `EE` to `F2`. Add `13EE` or `13F2` to `05C4`, the address following the call. The 147 bytes from `ERR_BEEP` through the final `RET` of `WAITF` match exactly after relocation.

The instruction at `19C0` in June and `19C4` in November is `B9 33 C2`. Read the operand as `C233` before consulting the comment on line 191. The separate post-tone delay is at `1A24` or `1A28`, after the write that clears the low bits.

## Trace boundaries

The [verifier](../../experiments/at-refresh-beep/verify/trace.py) starts independent excerpts with zeroed low memory, `DS = 0040` and `SS:SP = 0000:8000`. The manufacturing test byte at `0040:0012` is zero. Port `61h` returns supplied bit 4 plus the two most recent speaker control bits. The other input bits are zero. The log retains only the two control bits for writes to this port.

- Start `0323`. Stop before `0339` on success or `0322` on timeout. Try high then low, the same pair after 65,534 low samples, and each constant level.
- Start `059F`. Stop before `05CB` on success or `05BE` on rejection. Read `CX` here, before the alarm reuses it. The loop at this checkpoint lacks the earlier zero checks. The read windows in the article assume no full counter wrap.
- Repeat `059F` with 2,048 reads in June and 2,561 in November. Continue through `CALL` and stop before `HLT` at `05C4`. Expect timer control `B6` at port `43h` twice, then low and high divisor bytes at `42h` for each tone. The pairs are `00 05` and `B8 04`. Check each delay on entry to `WAITF` along with the current speaker state.
- Repeat each failing trace with bit 4 held low after the last test read. Cap execution at 500,000 instructions from `059F`. Check that the instruction pointer remains in the first polling loop and no speaker-off command has occurred.
- Enter `WAITF` separately. Stop before its `RET`. Compare repeated levels, an initial `AH = 20h` and a zero count with the model. With alternating levels and the first sample different from `AH`, a zero count takes 65,536 reads.

These stops isolate the diagnostic. The CPU executes ROM instructions while the harness supplies observations. It has no bus timing model and performs no DRAM refresh.
