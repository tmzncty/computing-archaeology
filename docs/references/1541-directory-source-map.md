# From track 18 to the C64 LIST loop

[Article](../io/why-list-4-missed-five-commodore-files.md) · [Experiment](../../experiments/1541-directory/)

## Inputs

Use raw files for the GitHub links. The [verifier](../../experiments/1541-directory/verify/trace.py) accepts the disk image compressed or decompressed. The disk digest covers the 174,848 decompressed bytes.

| Input | SHA-256 |
|---|---|
| [1541, 325302-01 and 901229-05](https://github.com/VICE-Team/svn-mirror/blob/6dab92f1876372341766a205a01423cefd4ae2b5/vice/data/DRIVES/dos1541-325302-01+901229-05.bin) | `d1d45afb46fd4e2b48d93ca367b889d75654a3b7acf73044e51f6d880c09369e` |
| [1541-II, 251968-03](https://github.com/VICE-Team/svn-mirror/blob/6dab92f1876372341766a205a01423cefd4ae2b5/vice/data/DRIVES/dos1541ii-251968-03.bin) | `326c289c38753323d7e8167897447cf61ef35189d82eb8d75210ece949adda7c` |
| [C64 BASIC 901226-01](https://github.com/VICE-Team/svn-mirror/blob/6dab92f1876372341766a205a01423cefd4ae2b5/vice/data/C64/basic-901226-01.bin) | `89878cea0a268734696de11c4bae593eaaa506465d2029d619c0e0cbccdfa62d` |
| [C64 KERNAL 901227-03](https://github.com/VICE-Team/svn-mirror/blob/6dab92f1876372341766a205a01423cefd4ae2b5/vice/data/C64/kernal-901227-03.bin) | `83c60d47047d7beab8e5b7bf6f67f80daa088b7a6a27de0d7e016f6484042721` |
| [1541-demo.1540024-02.d64.gz](https://www.zimmers.net/anonftp/pub/cbm/demodisks/drives/1541-demo.1540024-02.d64.gz) | `346744679ffec4dca501ac493134f7b88c6d96752a82399ea6e4279dbd99f36a` |

The image is one of [several demonstration disks](https://www.zimmers.net/anonftp/pub/cbm/demodisks/drives/index.html). The results for numbered listings depend on this particular file order. Check against Neufeld's [printed directory, pp. 19–20](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=19). His guide dates from 1984. The archive offers only a tentative date for this disk.

The [drive](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/README.md) and [host](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/README.md) assembly trees supply labels. The drive tree is a reconstruction. I assembled the pinned 1541-II source with ca65 and ld65 and compared it with the VICE image. Differences were confined to `$C000`, `$FEE6` and `$FFE5`. The verifier executes the archived binaries. All addresses below refer to the respective processor's own address space.

## Read the directory metadata

In this D64 image, 17 tracks of 21 sectors precede track 18. Sector 0 of that track therefore begins at `17 × 21 × 256 = 91,392`. The first two bytes point to track 18, sector 1. That sector links to sector 4, which ends the chain. Read 30 bytes at each offset `2 + 32i` for `i` from 0 through 7. Exclude the unused last slot. All fifteen active entries here have type `$82`, closed PRG files. Bytes 3–18 of each entry hold the name and bytes 28–29 give the block count, low byte first.[^layout]

The harness sums the free counts at sector-0 offsets `4t` for tracks 1–35 excluding track 18. It supplies the result at `$02FA` and `$02FC`. It reads no program contents and assumes the pinned image's geometry and valid directory chain.

## Drive execution

Map each 16 KiB drive image at `$C000`. Supply the block availability map at `$0500`, the current directory slot at `$0402` and a single output buffer at `$0300`. Logical channel 0 uses buffer 0. The internal directory reader uses channel 1 and buffer 1. Job 2 selects the map buffer.

| Entry | Work |
|---|---|
| `$C7B7`, `NEWDIR` | Prepare the title from the map header. Supply the effects of buffer selection and disk read in advance, returning immediately from `$F119` and `$F0DF`. |
| `$DAA7`, `LD20` | Start `STDIR` at `$EC9E` and retrieve the first byte in `$023E`. Return immediately from channel allocation at `$D1E2`. |
| `$C6CE`, `GETNAM` | Run the [entry formatter](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/trnsfr.s#L68-L178). At `$C4B5` supply the next selected slot, or set `$0253` negative to signal exhaustion. |
| `$ED0D`, `DIR10` | Observe each ready buffer. `$0244` holds the final byte index on the last fill. A zero here denotes a full intermediate buffer. |
| `$ED67`, `GETDIR` | Collect one byte per call through the byte marked with end of information, `$80` at `$F2`. |

The [drive listing code](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/lstdir.s#L17-L116) normally takes 27 text bytes from the name buffer. For the title and footer it backs up two bytes before writing the terminator. The title's 30 bytes follow a two-byte load address. Each file occupies 32 bytes. The 30-byte footer precedes a two-byte end marker. Thus `n` file entries require `32 × (n + 2)` bytes. The ordinary 256-byte listing buffer holds eight such units.

| Selected entries | Bytes delivered per fill |
|---:|---|
| 0 | 64 |
| 6 | 256 |
| 7 | 256, 32 |
| 14 | 256, 256 |
| 15 | 256, 256, 32 |

The shorter inputs supply prefixes of the same directory, holding the volume free count fixed. These are controlled tests of the refill boundary. Only the final row uses all fifteen entries. The harness bypasses filename matching and physical disk operations.

## Host execution

Use a fresh CPU instance for each command pair. Map BASIC at `$A000` and KERNAL at `$E000`. Call `$FD15`, `$E453`, `$E3BF` and `$A644` to initialize vectors, BASIC state and an empty program. Supply `$0800` and `$A000` as the lower and upper memory limits.

Enter at `$A486` with direct input at `$0200`, X set to `$FF` and Y to `$01`, just after the line editor. The ROM tokenizes both commands. Supply serial connection and close operations, an unpressed STOP key and character output. At `$EE13`, `ACPTR`, supply successive drive bytes and set bit 6 of `$90` on the last one. No serial wire timing is simulated.

| Address | Checkpoint |
|---|---|
| `$F4BF` | [KERNAL device load](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/load.s#L41-L104) saves the secondary address and chooses where to put the body. |
| `$E1A1` | [Direct load completion](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/basic/code26.s#L117-L140) reaches `FINI` at `$A52A` and then `LNKPRG` at `$A533`. |
| `$A480` | Stop after loading. Compare the body with reconstructed links at `$0801`, or unchanged links at `$0401` for the absolute load. |
| `$A69C`, `$A613` and `$A6C9` | [LIST](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/basic/code3.s#L1-L63) calls [FNDLIN](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/basic/code2.s#L81-L108), then checks the upper bound in `LIST4`. |
| `$FFD2` and `$E386` | Capture character output after clearing the load messages. Stop before the next READY prompt. Compare the exact byte sequence including carriage returns and trailing spaces. |

The first file link begins at stream offset 32, or `$081F` after normal loading. In separate copies clear byte 32 or byte 33. The first modification retains the full listing. The second leaves only the title. The absolute-load trial uses the unmodified stream on a fresh host with an empty BASIC workspace.

[^layout]: Commodore, *VIC-1541 Single Drive Floppy Disk User's Manual*, [tables 5.1–5.3](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=27). Table 5.3 labels its track examples for the 4040 and 8050. The sector links and slot offsets above are checked against this 1541 image.
