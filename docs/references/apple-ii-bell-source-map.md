# Finding the bell in an Apple II ROM and a ProDOS disk

[Article](../interaction/what-did-the-apple-ii-bell-return.md) · [Experiment](../../experiments/apple-ii-bell/)

## Inputs

The [verifier](../../experiments/apple-ii-bell/verify/trace.py) needs one ROM, the disk image and the single header. Use unmodified files. For GitHub links select the raw file. Digests cover the bytes on disk.

| Input | SHA-256 |
|---|---|
| [AppleWin Apple2.rom](https://github.com/AppleWin/AppleWin/blob/d3c98baeca3d1b79651080fcc0fb8a4528bf0b78/resource/Apple2.rom) | `f34e573b9de203203ac4a8c6cab7ab0f974facf13c40bf6e362fbb92197199f9` |
| [AppleWin Apple2_Plus.rom](https://github.com/AppleWin/AppleWin/blob/d3c98baeca3d1b79651080fcc0fb8a4528bf0b78/resource/Apple2_Plus.rom) | `fc3e9d41e9428534a883df5aa10eb55b73ea53d2fcbb3ee4f39bed1b07a82905` |
| [Asimov ProDOS_1.0.1_filer.po](https://mirrors.apple2.org.za/ftp.apple.asimov.net/images/masters/prodos/ProDOS_1.0.1_filer.po) | `b943f8791282bf5c5b690d0d58bba109da12c659582dfba83f51aef3288facbc` |
| [Chips m6502.h](https://github.com/floooh/chips/blob/7ef8776f637a6424ac615da64de6b968b06de791/chips/m6502.h) | `b3fc32a01f1f7cdc62f919ccba06cc20c2a333e7ca30c38189e31aa65868d46e` |

These are preserved images. The digests identify this experiment's inputs. They do not certify the distribution history of the disk or establish that every copy of an application contained these bytes.

## From file offsets to machine addresses

Map either 12 KiB ROM at `$D000`. Compare file offsets `$2BD9` and `$2CA8` with the [1979 listing, pp. 146–147](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/hardware/machines/a2_reference_manual_alt.pdf#page=157). The bell entry and the delay loop match across the two images. The speaker reads occur at `$FBE9`. The two utilities below each contain the same 12 bytes as `$FCA8–$FCB3`.

For the 140 KiB disk use 512-byte blocks in ProDOS order. In block 2 skip the four link bytes. Count 39-byte entries from zero, including the volume header. Both programs have storage type 2, a single index block pointing to data blocks. For file block `i` combine bytes `i` and `256+i` of that index, low byte first. Use the end-of-file field to trim the last block.[^files]

| File | Entry | Index block | File block containing bell | Disk block | Bell offset in disk | Bell offset in file | Entry in memory |
|---|---:|---:|---:|---:|---|---|---|
| FILER.SYSTEM | 3 | 60 | 44 | 104 | `$D0C0` | `$58C0` | `$78C0` |
| CONVERT | 4 | 111 | 13 | 124 | `$F98B` | `$1B8B` | `$3B8B` |

The block numbers are decimal. Use `$2000` as the base for each program separately. That is the documented load address for a startup system file.[^load] For `CONVERT` it also makes the absolute operands agree with the local code. For instance, the call at file offset `$2999` targets `$3B8B` and that bell calls `$3B7F`, the delay loop at file offset `$1B7F`.

To identify the programs, mask off the high bit of text bytes. Filer's version label starts at file offset `$3D84`. Its copyright line begins at `$3DCD` and Convert's at `$4957`.

## Execution boundaries

Count the entry opcode fetch as cycle 1. Use binary arithmetic, no interrupts, X zero, stack pointer `$FD` and a synthetic outer return to `$0200`. The harness initializes A to `$87`. Only accesses at `$C030` are logged. Absolute reads return zero in the fixture. Neither speaker read loop depends on the value read.

| Unmodified entry | First access | Last access | Stop before executing |
|---|---:|---:|---|
| Monitor `$FBD9` | 11,666 | 115,952 | `$0200` |
| Filer `$78C0` | 62 | 121,917 | `$0200` |
| Convert `$3B8B` | 62 | 122,041 | `$0200` |
| Convert caller `$498C` | 75 | 122,054 | `$4989` |

The caller starts just after the input call with carry clear. Its untaken carry branch, compare, taken branch and subroutine call add 2 + 2 + 3 + 6 cycles. The two silent trials substitute an immediate return or a load of zero followed by a return at `$3B8B`. Stop at the first fetch of `$4989` or `$499E`.

Two other trials modify private copies. To reproduce the manual's loop layout, use the Filer with absolute stores at `$78CA` and `$78D2` and long delay `$20` at `$78CE`. To test indexing, change Convert's absolute stores at `$3B95` and `$3B9D` to absolute,X. With X zero the discarded read selects exactly the same address as the write.[^bus] Neither trial represents an additional recovered program.

[^files]: Apple Computer, *ProDOS 8 Technical Reference Manual*, [p. 156, key pointer](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/os/prodos/ProDOS-8-Tech-Ref.pdf#page=174), [p. 162, sapling layout](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/os/prodos/ProDOS-8-Tech-Ref.pdf#page=180) and [p. 167, split pointers](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/os/prodos/ProDOS-8-Tech-Ref.pdf#page=185). In the latter paragraph the second byte belongs to the data block pointer illustrated in Figure B-7.
[^load]: Same manual, [p. 22, loading sequence, step 4](https://mirrors.apple2.org.za/ftp.apple.asimov.net/documentation/os/prodos/ProDOS-8-Tech-Ref.pdf#page=40).
[^bus]: MOS Technology, *MCS6500 Microcomputer System Hardware Manual*, 2nd ed., [Appendix A, tables A.3.2 and A.3.4](https://xotmatrix.com/6502/6502-single-cycle-execution.html).
