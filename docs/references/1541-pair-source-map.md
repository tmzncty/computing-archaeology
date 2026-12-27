# Two drives on one attention line

[Article](../io/how-two-1541s-heard-one-command.md) · [Experiment](../../experiments/1541-pair/) · [Captured checkpoints](../../experiments/1541-pair/trials.csv)

## Machines and programs

Use the [four pinned ROMs and toolchain from the C64 and 1541 experiment](1541-team-source-map.md#inputs). Both units use DOS 325302-01 + 901229-05. Use the [reconstruction for this revision](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/dos.s). Assembling it with `ca65 -g dos.s` and `ld65 -C dos.cfg -o dos.bin dos.o -Ln dos.lbl` produced a 16,384-byte image differing from the archived binary at `$C000` and `$FEE6` only. VICE runs the archived binary.

The [verifier](../../experiments/1541-pair/verify/trace.py) starts seven fresh instances of VICE 3.9. It selects model `c64c`, PAL, seed 1541 and the same hardware-level settings for both units. For each N in 8 and 9 it supplies `-driveNtype 1541 -driveNtruedrive +virtualdevN +iecdeviceN -driveNidle 0`. No disk is mounted.

The measurements use [pair.s](../../experiments/1541-pair/pair.s) with `MODE` set to 0, 1 or 2. The default mode 2 PRG is 709 bytes including the load address, SHA-256 `16460b03c572bf67d98166fd6f2d5cd40fce57c066cd0660832b06f2def5b80e`. The program uses the previous experiment's search routine and linker configuration. The drive segment runs at `$0500–$0570`. Its 113 bytes travel as 32, 32, 32 and 17 payload bytes. Each `M-W` also needs its six-byte header. A shared upload thus avoids four headers and 113 code bytes relative to mode 1, as well as the associated bus addressing and handshakes.

## Addressing control

In the first instance, stop at the C64's `$A474` ready path. The monitor places a short test at `$C100` that clears `$90`, calls `LISTEN` (`$FFB1`) with 8, calls it again with 9 and calls `SECOND` (`$FF93`) with `$6F`. No output payload follows. The script checks this control before printing the CSV.

| Host checkpoint | C64 status `$90` |
|---|---|
| `$C109`, after the first LISTEN | `$00` |
| `$C10E`, after the second LISTEN | `$00` |
| `$C113`, after SECOND | `$80` |

The [KERNAL](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/serial4.0.s#L7-L40) supplies the LISTEN bits. [SECOND](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/serial4.0.s#L116-L126) sends its argument as supplied and releases attention. Hence the bytes are `28 29 6F`. The [drive's comparison](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ser.atn.s#L52-L79) at `$E8A9` checks `$77`. A different LISTEN address fails the secondary address test at `$E8B7`. The branch to [`$E8FD`](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ser.atn.s#L121-L127) leaves the unit waiting for ATN release at `$E902`. At the last stop the verifier finds `$29` in unit 8's data byte at `$85` and `$28` in unit 9's.

## Shared addressing

The [RAM symbols](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ramvar.sf.s#L22-L27) are `LSNADR` at `$77`, `TLKADR` at `$78` and `ATNPND` at `$7C`. At `$EB43` the [startup code](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/dskint.sf.s#L153-L162) makes the talk address and derives the listen address with an exclusive OR. The one-byte change to unit 9 uses this command on channel 15.

```text
4D 2D 57   77 00   01   28
   M-W     address size value
```

Neufeld's [published procedure, pp. 95–96](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=95) writes **both** bytes. The experiment leaves `$78` alone. The first six code bytes at `$0500` are `A5 78 49 60 85 77`, restoring the normal listener. Masks `$43` and `$8C` then select the first-row columns of units 8 and 9. The C64 uses `$30`. Each of the eight bits belongs to one mask.

The [attention handler](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/ser.atn.s#L4-L36) records a pending request and the [idle loop](https://github.com/mist64/dos1541/blob/bfaf45a237095a495aa4902224a9b08943c7c8ca/idle...sf.s#L10-L20) services it after command execution. Compare Commodore's [ATN response and listener hold-off limits](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-06-input_output_guide.pdf#page=31) with the host's [send loop](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/serial4.0.s#L40-L76). The measured interval between `$ED5A` and `$ED66` includes leaving the wait and setting up the bit counter.

For VICE's handling of the shared line, see the [Debian VICE 3.9 source archive](https://deb.debian.org/debian/pool/contrib/v/vice/vice_3.9+dfsg.orig.tar.xz), SHA-256 `41403facb3864deaa579e4ebf5c4bce6253127d74e27e7f0c10ffe52a217a177`. In `src/iecbus/iecbus.c` lines 353–461 the multi-unit path updates the drives and signals ATN to each enabled true drive. In `src/c64/c64iec.c` lines 126–138, `iec_update_ports` combines the port contributions with AND. Either drive can hold the line low.

## Measuring the three schedules

The six remaining instances run BASIC programs using the [same monitor load and keyboard setup](1541-team-source-map.md#start-state) as the one-drive trial. Each mode runs once with extra stops and once without them. All common observations must match. Monitor memory reads cause no extra serial requests from the C64.

`cycles` is the C64 stopwatch, reset at the ready path. `c64`, `drive8` and `drive9` are decimal samples of `C:$C000`, `8:$05C0` and `9:$05C0`. Before a search initializes its counter, the value is just prior RAM contents. In particular, 255 at host entry is not a score. `address8` and `address9` each concatenate two hexadecimal bytes, listen then talk. `pending8` samples drive 8's `$7C`.

| Stop | Interpretation |
|---|---|
| `main` | Start the clock comparison at the first instruction of the host routine. |
| `ready` | Upload calls have returned. This does not imply that every drive has finished interpreting the last command. |
| `launch` | About to start unit 8. In mode 1 the address write has been sent but unit 9 still shows `29 49` at this stop. |
| `after8` | First launch call has returned. In both shared modes unit 9 shows `28 49`. |
| `wait`, `bits` | Mode 0 only, during the first LISTEN for unit 9. |
| `local`, `hit`, `join` | Before the C64 search, just after its 10th, 20th and 30th solutions, and before requesting either result. These are host observations of emulator state. They do not establish cycle-aligned processor starts. |
| `done` | Both results have arrived. Stop after storing the sum. The host checks serial status and carriage return on each read and uses a short turnaround pause between replies in all modes. |
| `success` | The program has accepted the sum and printed the results. The verifier checks the three individual counts at `done` and saves the drive code from each memory space at `success` to compare it with the linker output. |

Use `done − main` for elapsed cycles. This includes every upload, address change, launch, retrieval and the turnaround pause. It excludes BASIC startup and printing. The previous one-drive study provides context for solo cost. Its 244,556-cycle solo trial is a separate measurement of the same search routine, outside these three schedules.
