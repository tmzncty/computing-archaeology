# Following U3 across the serial bus

[Article](../io/when-the-c64-waited-for-its-drive.md) · [Experiment](../../experiments/1541-team/) · [Captured observations](../../experiments/1541-team/trials.csv)

## Inputs

Use the two C64 ROMs and **first** drive image in the [directory study's hash table](1541-directory-source-map.md#inputs), plus the character generator below. The [verifier](../../experiments/1541-team/verify/trace.py) checks all four SHA-256 hashes. It needs no demonstration disk.

| VICE option | Local filename |
|---|---|
| `-basic` | `basic-901226-01.bin` |
| `-kernal` | `kernal-901227-03.bin` |
| `-chargen` | [`chargen-901225-01.bin`](https://github.com/VICE-Team/svn-mirror/blob/6dab92f1876372341766a205a01423cefd4ae2b5/vice/data/C64/chargen-901225-01.bin) |
| `-dos1541` | `dos1541-325302-01+901229-05.bin` |

The character generator's SHA-256 is `fd0d53b8480e86163ac98998976c72cc58d5dd8eb824ed7b829774e74213b420`. The recorded build used Debian cc65 2.19 and [VICE 3.9, Debian amd64 package 3.9+dfsg-1](https://deb.debian.org/debian/pool/contrib/v/vice/vice_3.9+dfsg-1_amd64.deb). See the package's `usr/share/doc/vice/html/vice_12.html` for the monitor's device addressing, conditional breakpoints and stopwatch. The assembly label references below come from the pinned [C64](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/README.md) and [drive](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/README.md) trees. The drive tree reconstructs the 1541-II. For the selected 1541 binary see also the [matching short-board revision](1541-pair-source-map.md#machines-and-programs).

## Start state

The verifier starts `x64sc` in console mode with default resources, random seed 1541, PAL C64C, sound off and warp enabled. Unit 8 uses type 1541, `-drive8truedrive`, `-drive8idle 0`, `+virtualdev8` and `+iecdevice8`. This selects hardware-level drive emulation without idle traps, virtual device traps or a filesystem device substituting for the drive.

At the BASIC ready path (`$A474`) load the PRG through monitor device 0. Set `$2D–$32` to three copies of the first address after the program, low byte first. Queue `RUN` and return at `$0277` and put 4 at `$C6`. Reset the monitor stopwatch here. BASIC executes line 10, `SYS 2061`. The default build is 637 bytes including the two-byte load address, with SHA-256 `b584b727da33af3ce5e0f115ae352e0e49f29b6d9dd412943d66d9fe91246337`.

The [linker](../../experiments/1541-team/team.cfg) places the drive routine inside the host file but resolves its run addresses at `$0500`. The C64 sends 32, 32, 32 and 4 code bytes to offsets `$00`, `$20`, `$40` and `$60`. The drive's search uses `$05C0–$05E1`, the host's `$C000–$C021`. Each region holds a counter, four eight-byte arrays and a temporary queen bit. The routine initializes the count and row zero, writing subsequent rows as it descends.

## Trace boundaries

All timestamps in the CSV are from **C64 execution breakpoints**. Read the last field of VICE's `.C:` instruction line. The drive's private clock never enters the subtraction. The monitor reads both memory spaces at a host stop. These are observations of emulator state at those stops, with no claim of electrical simultaneity or instruction-by-instruction synchronization.

| Event | Meaning |
|---|---|
| `solo_start`, `solo_end` | Before loading the all-columns mask and immediately after the solo search returns. |
| `upload`, `launch` | Before setting up the first write and before launching each search. The first difference is the one-time installation cost. |
| `flush`, `local` | Before and after `JSR UNLSN` for `U3`. Check `$95` for `$33` before the call and the drive buffer at `$0200` for `55 33` after it. |
| `hit` | Just after the C64 increments its counter. Stop at 10, 23 and 37 in the first `$0F` trial. |
| `join` | Just before starting the `M-R` request. The drive can still be working. |
| `wait`, `bits` | The first visit to each of `$ED5A` and `$ED66` after the first `join` in the `$1F` trial. |
| `done` | The host has read the reply, untalked, added and stored the sum. Check solo, remote, sum, carriage return and serial status `$40`. |
| `success` | All three comparisons passed and the last result was printed. Excluded from the timing. |

`mask` is hexadecimal. The other numeric fields are decimal. `c64`, `drive` and `pending` sample `C:$C000`, `8:$05C0` and `8:$007C`. Before initialization a count may contain power-up RAM or the previous run's value. Each batch starts at the first `solo_start` or at `upload` and ends at the corresponding `solo_end` or `done`. Thus intermediate loop bookkeeping is included. For `$0F` and `$1F` the script repeats the experiment without the extra `hit` or `wait` and `bits` stops and checks all common observations.

## Where the wait occurs

1. [C64 output](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/serial4.0.s#L143-L184) saves the last character. [`LIST1`](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/serial4.0.s#L11-L38) flushes it with EOI. The [drive listener](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/ser.listn.s#L71-L99) passes received bytes to [`PUT`](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/tst2.s#L179-L191), which marks `CMDWAT` at `$0255` on the last byte.
2. After [UNLISTEN and the release of attention](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/ser.atn.s#L36-L44), the [bus handler](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/ser.atn.s#L99-L127) returns to [the idle loop](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/idle...sf.s#L1-L26). `JSR PARSXQ` at `$EBFC` starts command processing. [`U3`](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/block.s#L1-L23) reaches buffer 2.
3. When the C64 next asserts attention, the [drive interrupt](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/irq.s#L4-L29) calls [`ATNIRQ` at `$E853`](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/ser.atn.s#L4-L16). It records a pending request. The drive program leaves interrupts enabled. After the command returns, the [1541 idle loop](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/idle...sf.s#L15-L20) tests the flag at `$EBFF–$EC03`. If set, `$EC04` jumps directly to `ATNSRV` at `$E85B`. The 1541-II instead jumps via [`PTCH30`](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/vector.s#L106-L110).
4. In the host [send routine](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/serial4.0.s#L40-L76), `NOEOI` calls [`DEBPIA`](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/serial4.0.s#L280-L285) until DATA is high. In the five-column run the first such stop is at 1,043,064 cycles, the first bit loop at 1,097,078. The drive count has risen from 30 to 64. On this path the host is trying to address the listener for the new command.
5. The request is `4D 2D 52 C0 05`. [`MEMRD`](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/memrw.s#L23-L45) takes the single-byte path. The C64 addresses the drive as talker and reads the count and [trailing carriage return](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/tst4.s#L80-L112) through channel 15.

For the hardware connection see Commodore's [November 1985 service manual, “The Serial Interface”](https://www.radioedintorni.it/Immagini/RetroComputer/Riparazioni-1541/1541_Service_Manual-1985.pdf#page=12). The diagram and the firmware serve different purposes. The diagram identifies the signal path. The measured wait comes from the emulator.
