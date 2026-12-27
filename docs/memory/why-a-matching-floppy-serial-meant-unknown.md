# Why a matching floppy serial number could mean “I don't know”

Take a floppy out of drive A and put it back. The drive can report the removal. DOS can read the same volume serial number it saw before. Can it still use the sectors it has in memory?

In one MS-DOS 4.00 path the answer depends on whether **even one buffer for A contains changes waiting to be written**. With such a buffer DOS keeps going. With only clean buffers it prepares to learn the disk all over again.[^kernel]

[Source map](../references/floppy-media-check-source-map.md) · [Runnable experiment](../../experiments/floppy-media-check/) · [Earlier investigation of the floppy timer](../architecture/why-the-floppy-driver-kept-the-date.md)

## Historical record

### What the mechanism remembers

TEAC's specification for three FD-235HF variants gives a precise example. Powering up or removing the disk asserts DISK CHANGE. Inserting a disk leaves the indication in place. Clearing it requires a disk installed and a STEP command while the drive is selected. With the DC34 strap the signal goes to pin 34.[^teac]

That gives the computer a chance to notice a swap even if it was busy during the entire exchange. A person can also put the original disk back. The drive reports the same event in both cases.

IBM's September 1985 PC AT technical reference shows the host side of a change-line interface. The two manuals describe separate examples. There is no assumption that IBM fitted this TEAC mechanism to the AT.

- In the IBM listing, the status service (`INT 13h`, `AH=16h`) for a change-line drive checks bit 7 of the digital input register at port `03F7h`. The documented active result is `AH=06h` with carry set.[^ibm]
- A separate routine, `MED_CHANGE`, handles an active signal by issuing seeks to cylinders 1 and 0 and sampling again. It records a timeout if the line stays active. This is how a head movement enters the story even before discussing which file the operator wanted.[^seek]

### A quiet line and a two-second exception

The archived DOS driver asks the ROM about drive capabilities at initialization. Follow a removable drive with change-line support, no saved change indication and no special formatting request. At media check, carry from the ROM status call leads to a fresh examination of the volume. On the successful path here the driver obtains a valid extended boot record.[^driver]

What if carry is clear? A comment in `MSDISK.ASM` says these drives skip the two-second check. Inside the called routine, `LOSECHNG` tells a more specific story. Its authors report that some drives could lose an indication when another drive was accessed. They name no model.[^switch]

| Quiet line | Driver action |
| --- | --- |
| Last drive matches | Return 1, assume unchanged |
| Different last drive, 1–36 ticks since this drive's saved access | Return 0, unknown |
| Different last drive, 37 ticks since this drive's saved access | Examine the volume |

The timer's usual positive answer gets downgraded to zero on the second row. The third row can still end in zero, but only after doing more work. The [midnight study](../architecture/why-the-floppy-driver-kept-the-date.md) covers the timer's zero-interval safeguard and date rollover.

### Which comment describes the serial check?

The driver has two copies of a number to compare. An earlier Build BPB request can save the volume serial in the drive's data structure. BPB stands for BIOS Parameter Block, the disk layout information DOS needs. A later media check reads the boot sector again. A flag gates the operation that would overwrite the saved identity. This distinction matters because both requests call `GETBP`.[^bpb]

For an extended boot signature of `29h`, the introduction to `CHECK_VID` promises 1 on equality. A later comment predicts zero. The instructions decide the question.[^compare]

1. Compare the low words and then the high words. Either mismatch leads to `MOV SI,-1`.
2. On equality, `XOR SI,SI` clears the result. The jump to `VID_NO_Changed` clears a saved change flag and leaves `SI` at zero.
3. The driver stores `SI` in the request. The kernel inspects the result byte. The three values are `FFh` for changed, `00h` for unknown and `01h` for unchanged.[^packet]

### The kernel asks what it would lose

Follow a successful request on a subsequent access, with the first-access byte zero and no volume-label override. A dirty buffer holds an update awaiting writeback. DOS checks the unit number as well as the dirty bit. A pending write to B cannot settle a question about A.[^kernel]

| Driver result | No dirty buffer for A | Dirty buffer for A |
| --- | --- | --- |
| Unchanged | Keep | Keep |
| Unknown | Rebuild | Keep |
| Changed | Rebuild | Disk change error path |

On the rebuild path DOS marks the free-space count unknown, frees matching clean buffers and proceeds toward another Build BPB request. On a definite change, encountering a dirty buffer for that unit takes the error branch. Depending on driver support, this can fail directly or enter wrong-disk handling with fail and retry options. The table stops before any operator response.[^error]

## Engineering reconstruction

A clean sector can be read again. Throwing away the sole modified copy could lose an update. Keeping it carries a different risk if the operator really did substitute another disk. This asymmetry explains why the same evidence might justify two cache decisions. It cannot tell us how developers weighed those risks.

There is a way to test the limits of the serial number without assuming someone made a bit-for-bit copy. In this very source tree, `DISKCOPY` tries to give a copy a fresh serial. For a qualifying media descriptor and boot signature it adds the date and time register pairs in two independent 16-bit sums.[^copy]

| Input | High word | Low word |
| --- | --- | --- |
| Date | Year | Month × 256 + day |
| Time | Hour × 256 + minute | Second × 256 + hundredths |

Month and second have **exactly the same weight**. Move the date forward from January 1 to February 1 of the same year and move the clock back one second within the minute. Both sums can stay the same. Two different copies could therefore present the same number. The source establishes the arithmetic. It does not say that this possibility motivated the driver's zero result.

## Experiment

Run from the repository root.

```bash
python experiments/floppy-media-check/media_check.py
```

| Synthetic local time | High word | Low word | Serial |
| --- | --- | --- | --- |
| 1989-01-01 12:34:01.00 | `07C5 + 0C22` | `0101 + 0100` | `13E70201` |
| 1989-02-01 12:34:00.00 | `07C5 + 0C22` | `0201 + 0000` | `13E70201` |

Give A the first saved number and present the second after an active indication. Hold both constant and move the only dirty buffer from A to B. The driver says *unknown* both times. The kernel goes from *keep* to *rebuild*. Now advance the second clock by one second. With A dirty, the different serial leads to the error path.

The [optional instruction check](../../experiments/floppy-media-check/#optional-instruction-check) reassembles the two additions and stores, the serial comparison and selected kernel branches. Both times produced `13E70201`. Changing either word independently produced `SI=FFFFh`, while equality produced `0000h`. All twelve combinations of three driver answers, two buffer owners and two dirty states agreed with the model for a single buffer.

These are constructed register inputs. We have neither measured the incidence of duplicate numbers nor run an entire DOS system through a physical exchange. A *keep* result establishes a control-flow decision. It says nothing about where a later write actually landed.

The [next study](why-floppy-sector-zero-could-mean-one.md) follows the same copy utility into its track read, where the first sector is requested with a zero.

## What this teaches us

The drive remembers an event. The boot sector supplies a number. The buffer records an obligation to preserve an edit. To understand why DOS can keep a disk it cannot positively identify, follow the return value all the way to the code responsible for that edit.

## Sources

[^teac]: TEAC, *FD-235HF-A529/A540/A591 Micro Floppy Disk Drive Specification*, rev. B, [section 8.3.12, p. 20](https://bitsavers.trailing-edge.com/pdf/teac/floppy/FD235/FD-235HF-A529_A540_A591_Specification_Rev_B.pdf#page=23), [signal timing, fig. 8.3-4](https://bitsavers.trailing-edge.com/pdf/teac/floppy/FD235/FD-235HF-A529_A540_A591_Specification_Rev_B.pdf#page=26) and [section 11.4, p. 31](https://bitsavers.trailing-edge.com/pdf/teac/floppy/FD235/FD-235HF-A529_A540_A591_Specification_Rev_B.pdf#page=34), preserved by Bitsavers.
[^ibm]: IBM, *Technical Reference*, Personal Computer AT, September 1985, DISKETTE listing, [p. 5-98](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=270), [p. 5-103](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=275) and [p. 5-114](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=286), scan at minus zero degrees. The [source map](../references/floppy-media-check-source-map.md) explains a reversed zero-flag comment.
[^seek]: IBM, same listing, [pp. 5-105–106, lines 974–1011](https://www.minuszerodegrees.net/manuals/IBM/IBM_5170_Technical_Reference_6280070_SEP85.pdf#page=277).
[^driver]: IBM and Microsoft, MS-DOS 4.00 source preserved by Microsoft, [drive initialization](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSINIT.ASM#L916-L935) and [media check](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MS96TPI.INC#L53-L106).
[^switch]: Compare [the outer dispatch](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L239-L265), [the inner drive comparison](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MS96TPI.INC#L71-L94) and [the timer](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L309-L361).
[^bpb]: [Build BPB](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L376-L391) and [conditional ID transfer](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L711-L765).
[^compare]: [Boot record layout](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/INC/BOOTFORM.INC#L7-L35), [both comments and code](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MS96TPI.INC#L165-L246) and [flag reset](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MS96TPI.INC#L500-L513).
[^packet]: [Driver result store](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/BIOS/MSDISK.ASM#L267-L275) and [kernel request fields](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/INC/CONST2.ASM#L156-L171).
[^kernel]: [Result dispatch](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/DOS/FAT.ASM#L496-L516), [dirty-buffer search](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/DOS/FAT.ASM#L547-L588) and [buffer fields and masks](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/INC/BUFFER.INC#L9-L48).
[^error]: [New disk processing](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/DOS/FAT.ASM#L588-L666) and [wrong-disk branch](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/DOS/FAT.ASM#L518-L545).
[^copy]: DISKCOPY, [first track and head test](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L971-L986) and [MAYBE_ADJUST_SERIAL](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/CMD/DISKCOPY/DISKCOPY.ASM#L1015-L1085).
