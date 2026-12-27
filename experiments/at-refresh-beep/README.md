# Can the AT time an alarm with the signal it just rejected?

[Article](../../docs/architecture/how-the-at-timed-its-own-error-beep.md) · [Manual pages, ROM offsets and trace boundaries](../../docs/references/at-refresh-beep-source-map.md)

## Default run

From the repository root, use Python 3.11 or later. The model uses the standard library.

```bash
python experiments/at-refresh-beep/refresh_beep.py
```

Each input is a sequence of port reads. The generator spaces 512 changes across a chosen number of reads, beginning low. Try `rate_samples(2048)`. At checkpoint `11h` the June ROM rejects this sequence and November accepts it. The table also probes both sides of the inclusive limits. The model assumes fewer than 65,536 reads for these rate trials.

Compare the two cases at the end. An early timeout spends one count per read. During the alarm, a repeated level can cost no counts at all. `None` from `waitf` means the sample stream ended before the wait finished. The finite stream is a limit imposed by the experiment.

The tone table assumes the speaker was off and ordinary manufacturing test mode was inactive. Its times assume one counted interval per refresh request. Neither host speed nor port reads determine those estimates. The experiment produces no sound.

## Optional ROM check

Use local copies of the [June and November 1985 PCjs images](../../docs/references/floppy-motor-source-map.md#locate-the-images), as JSON5 or decoded binaries. The verifier reuses the motor experiment's loader and verifies both hashes. It downloads nothing. In an isolated Python environment run

```bash
python -m pip install unicorn==2.1.4
python experiments/at-refresh-beep/verify/trace.py \
  /path/to/ATBIOS-REV2.json5 /path/to/ATBIOS-REV3.json5
```

The verifier compares the decisions, port writes and 135 delay requests with the model. It runs a second version of each alarm with the refresh indication held low. The instruction cap keeps the experiment bounded. These are excerpts with synthetic inputs. They cannot identify a failing part, predict real poll counts at a given CPU speed or establish IBM's reasons for revising the test.
