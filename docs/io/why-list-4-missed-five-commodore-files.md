# Why LIST 4 missed five Commodore files

Commodore's 1541 test disk has five files that occupy four blocks each. Load its directory on a Commodore 64 and try three commands.

```basic
LOAD "$",8
LIST 4
LIST 13
```

In the ROM experiment below, `LIST 4` gives a blank line. `LIST 13` shows eleven files, including all five four-block files. It misses the last thirteen-block file.

The explanation begins inside the floppy drive. It has a 6502 processor, 2 KiB of RAM and enough knowledge of the computer at the other end of the cable to manufacture a BASIC listing.[^drive]

## Historical record

### The directory on the disk

Commodore tells the owner to type `LOAD "$",8` and then `LIST`. The same manual describes a very different arrangement on the disk. On track 18, sector 0 holds the block availability map and disk identification. The next sector starts a chain of directory sectors. Each can hold eight file entries. An entry records a type, the track and sector of the first data block, a padded name and a two-byte block count, among other fields.[^manual]

The preserved `1540024-02` disk has two directory sectors, 1 and 4. They hold fifteen live entries. Here are their block counts in disk order, with the sector boundary marked.[^demo]

```text
sector 1                              sector 4
13   5   4   1   4   11   9   4    |  4   6   4   14   9   5   13
```

The counts add up to 106. The map reports 558 blocks free outside the directory track. Together they account for the 664 blocks available on a newly formatted disk. Gerald Neufeld's 1984 guide prints this same sequence of names and counts, down to the final `RANDOM FILE`.[^demo][^drive]

### The directory the drive sends

The dollar sign has special meaning on the load channel. The drive's DOS takes a separate path through `LOADIR`. It builds a title from the disk header, one line per selected file and a final line showing the free space. Each line begins with a two-byte link, then a two-byte BASIC line number. The line number is zero for the title, **the file size in blocks** for a file, and the free block count for the last line.[^format]

Look at the first six bytes of the resulting stream.

| Offset | Bytes, hexadecimal | Meaning |
|---:|---|---|
| 0 | `01 04` | Suggested load address `$0401` |
| 2 | `01 01` | Link to the next line |
| 4 | `00 00` | Title line number, drive zero |

The next line begins at stream offset 32 with `01 01 0D 00`. That is another link to `$0101`, followed by 13 for `HOW TO USE`. In fact **every line points to `$0101`**. The drive writes the same pair of bytes each time.[^format]

### Two processors typeset one column

The drive puts quotation marks around the name, converts padding to ordinary spaces and adds the file type. It also adjusts the leading spaces at block counts 10 and 100. The C64 will print the line number in decimal followed by a space. The drive anticipates the width of those digits before the computer has rendered any of them.[^spacing]

```text
13   "HOW TO USE"       PRG
5    "HOW PART TWO"     PRG
4    "VIC-20 WEDGE"     PRG
1    "C-64 WEDGE"       PRG
```

The opening quotes line up. The digits themselves never crossed the cable as text. For the first file the drive sent the integer 13 as `0D 00`.

## Engineering reconstruction

### Why the impossible links work

The C64's normal BASIC load supplies its own destination, `$0801` in this setup. The KERNAL consumes the two address bytes, then loads the body there. BASIC's `LNKPRG` walks the body looking for the zero that ends each line. It writes the address of the following line into the link it just passed.[^load]

| Line | Address in C64 RAM | Link from drive | Link after BASIC repairs it |
|---|---|---|---|
| Disk title | `$0801` | `$0101` | `$081F` |
| HOW TO USE | `$081F` | `$0101` | `$083F` |
| HOW PART TWO | `$083F` | `$0101` | `$085F` |
| BLOCKS FREE. | `$09FF` | `$0101` | `$0A1D` |

There is one condition. Before it searches for a line ending, BASIC checks the **high byte** of the old link. Zero signals the end of the program. This lets the drive stream a listing without knowing where the host will place it. The high byte still has to tell BASIC that another line exists.

The two bytes at the very front serve a different purpose. Type `LOAD "$",8,1` and the KERNAL honors `$0401`. On the usual C64 memory map that lands in screen RAM. Neufeld warns readers about the resulting screen garbage. Our trace checks the destination before any screen editor can touch it.[^absolute]

### Why a line number stops being a useful index

When a user enters numbered BASIC lines, the C64 keeps them in order. Its listing code can therefore perform two separate operations.[^order]

1. `FNDLIN` walks forward to the first line whose number is at least the requested start.
2. `LIST` prints from there until it encounters a number above the requested end. It never checks the lower bound again.[^list]

For `LIST 4`, both limits are 4. The search passes the title and stops at 13. The output loop issues a carriage return, sees that 13 exceeds 4 and quits. None of the five later matches gets a chance.

For `LIST 13`, the search stops at the same place. This time 13 qualifies. The smaller numbers following it also pass the upper-bound test, right up to `DISPLAY T&S` at 14. That is where the listing stops. The second 13 is still three entries away.

## Experiment

The [standard-library experiment](../../experiments/1541-directory/) constructs the bytes from the test disk's directory metadata. The optional verifier runs the 1541 and 1541-II formatters separately, then feeds each byte stream into the C64 KERNAL and BASIC ROMs. Both paths produced the following results.

| Command after normal load | Lines printed | Which lines |
|---|---:|---|
| `LIST` | 17 | Title, all fifteen files and free space |
| `LIST 4` | 0 | A carriage return only |
| `LIST 13` | 11 | HOW TO USE through CHECK DISK |
| `LIST 4-13` | 11 | Exactly the same output as `LIST 13` |
| `LIST 14` | 4 | DISPLAY T&S through RANDOM FILE |

Two changes to the byte stream test the link explanation. In the first file's link, replace `01 01` with `00 01`. All 17 lines survive. Try `01 00` instead. Only the disk title remains. These trials change a copy of the transfer in memory.

The 544-byte transfer also shows how little storage the drive needs to devote to the outgoing listing. Both ROMs filled the same 256-byte buffer three times, delivering 256, 256 and 32 bytes. The [source map](../references/1541-directory-source-map.md) accounts for the boundaries and identifies which parts of the disk and serial hardware the verifier supplies.

## What this teaches us

Commodore could show a directory using a command the computer already had for displaying programs. The drive supplied the layout, BASIC supplied the numbers and the host rebuilt the links. The arrangement worked even when several files had the same size. Asking for a single numbered line exposes the one expectation the drive left unmet. The disk has its own order.

One of the five missing files, `DISK ADDR CHANGE`, shows how to write to the drive’s own RAM. [Eight queens in a floppy drive](eight-queens-in-a-1541.md) follows that command into the 1541.

## Sources

[^drive]: Commodore, *VIC-1541 Single Drive Floppy Disk User's Manual*, P/N 1540031-02, [p. 5, specifications](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=8), and Gerald Neufeld, *1541 User's Guide*, Datamost, 1984, [pp. 328–329, file manager and controller](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=328).
[^manual]: Commodore, [p. 11, directory loading](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=14) and [pp. 24–25, tables 5.1–5.3](https://www.commodore.ca/wp-content/uploads/2018/11/commodore_vic_1541_floppy_drive_users_manual.pdf#page=27).
[^demo]: [Zimmers archive of drive demonstration disks](https://www.zimmers.net/anonftp/pub/cbm/demodisks/drives/index.html), [1540024-02 image](https://www.zimmers.net/anonftp/pub/cbm/demodisks/drives/1541-demo.1540024-02.d64.gz). The archive is uncertain about its date. Neufeld, [pp. 19–20, viewing the supplied diskette](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=19).
[^format]: Michael Steil's reconstructed 1541 DOS source, [dollar-sign dispatch](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/open.s#L34-L41), [directory preparation](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/open.s#L354-L403) and [listing buffer](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/lstdir.s#L1-L116). See the [reconstruction history](https://www.pagetable.com/?p=1063).
[^spacing]: [Drive name and size formatting](https://github.com/mist64/dos1541/blob/d7622f3ba3f0653c4002c0ca343d662a9a62213d/trnsfr.s#L106-L177) and [C64 output loop](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/basic/code3.s#L22-L49) in the reconstructed sources.
[^load]: [KERNAL load destination](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/kernal/load.s#L41-L104), [BASIC direct load completion](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/basic/code26.s#L117-L140) and [`FINI` and `LNKPRG`](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/basic/code1.s#L123-L151).
[^absolute]: Neufeld, [p. 116, warning about the directory load address](https://datassette.s3.us-west-004.backblazeb2.com/manuais/1541_users_guide.pdf#page=116).
[^order]: Commodore, [*Commodore 64 User's Guide*, chapter 3, p. 34, “Editing Tips”](https://www.commodore.ca/manuals/c64_users_guide/c64-users_guide-03-beginning_basic_programming.pdf#page=4).
[^list]: C64 BASIC, [`FNDLIN`](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/basic/code2.s#L81-L108) and [`LIST`, including the order of `CRDO` and the comparison](https://github.com/mist64/c64rom/blob/5af165d73077625cbb0ebde68c603d7927a6110f/basic/code3.s#L1-L63).
