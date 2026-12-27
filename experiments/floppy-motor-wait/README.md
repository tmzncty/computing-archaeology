# Which floppy accesses pay for motor startup?

[Article](../../docs/architecture/how-long-did-ibm-wait-for-a-floppy-motor.md) · [Manual pages and ROM offsets](../../docs/references/floppy-motor-source-map.md)

## Default run

From the repository root use Python 3.11 or later with the standard library.

```bash
python experiments/floppy-motor-wait/motor_wait.py
```

The first comparison changes the operation and the remembered motor bit. The PC column counts startup loop instructions. The 1985 AT column gives the requested service time when the operating system leaves the wait to the BIOS.

The next comparison substitutes different parameter bytes, in eighths of a second. A value of 4 exposes the January 1984 read floor of 5 and write floor of 8. Both become 8 in the 1985 timed path. A value of 10 survives in both versions. The final example inserts a second drive access just before timeout. Both motors are disabled together on tick 73. The eight-bit counter cycles back to zero on tick 329.

The model assumes functioning drives, no change indication and a fixed schedule of ticks. It omits seeks, data transfer, retry costs, power consumption and acceleration. It cannot measure time to the first successful read.

## Optional ROM check

Use the two [1981 PC images](../../docs/references/pc-serial-timeout-source-map.md#from-a-printed-address-to-a-file-offset) and three [AT images](../../docs/references/floppy-motor-source-map.md#locate-the-images) locally, either as PCjs JSON5 or decoded binary files. The script checks their hashes and downloads nothing. In an isolated Python environment run

```bash
python -m pip install unicorn==2.1.4
python experiments/floppy-motor-wait/verify/trace.py \
  /path/to/ATBIOS-REV1.json5 /path/to/ATBIOS-REV2.json5 /path/to/ATBIOS-REV3.json5 \
  /path/to/PCBIOS-REV1.json5 /path/to/PCBIOS-REV2.json5
```

The stock AT tables all give eight units. Compare the shorter input before drawing conclusions about the minimum. The script also exercises the June hook, a forced motor restart, synthetic refresh samples and two shutdown schedules. Expect off commands at ticks 37 and 293 with A alone, or 73 and 329 with B added. See the [execution boundaries](../../docs/references/floppy-motor-source-map.md#execution-boundaries) for exact inputs. No time service, physical motor or complete operating system runs here.
