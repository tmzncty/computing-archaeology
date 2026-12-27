# Checking a serial timeout against two 1981 IBM PC ROMs

[Article](../io/why-the-first-pc-could-miss-a-serial-timeout.md) · [Experiment and reproduction commands](../../experiments/pc-serial-timeout/)

## Paper trail

| Source | Printed location | Scan or figure | What to inspect |
| --- | --- | --- | --- |
| DEC, *VT100 Series Technical Manual*, EK-VT100-TM-002, second edition, September 1980 | 3-4 to 3-7 and 4-28 | [46–49](https://vt100.net/dec/ek-vt100-tm-002.pdf#page=46), [78](https://vt100.net/dec/ek-vt100-tm-002.pdf#page=78) | Basic terminal signal policy, active and passive 20 mA arrangements, and what the processor can read. The description is specific to this terminal. |
| IBM, *Personal Computer Technical Reference*, 6025005, first edition, August 1981 | 2-123 to 2-127, 2-147 | [142–146](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=142), [166](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=166) | Figure 22 separates the UART from the interface circuits. Use the connector diagram for pin assignments. Chip pins and connector pins have different numbers. |
| IBM, same edition | 2-135 to 2-138, 2-142 to 2-145 | [154–157](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=154), [161–164](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=161) | Divisor and 16× reference, holding versus shift register, modem control and status. Use the logical register bits when reading the BIOS. |
| IBM, same edition | A-20 to A-23 | [213–216](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=213), [alternate scan of A-22](https://ps2.infania.net/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=215) | Compare the contract at lines 1429–1434, dispatch at 1500–1501, send at 1553–1594 and receive at 1598–1627. The two scans reproduce the same edition. |
| Frank da Cruz, Kermit Project, Columbia University, “Serial Port and Modem Cables,” November 28, 2006 | Direct Serial Connections | [Figure II-6 and discussion](https://www.columbia.edu/kermit/cable.html#x4) | Distinguishes local jumpers from crossed controls. This later wiring comparison supplies no evidence about which cable IBM customers used in 1981. |

## From a printed address to a file offset

The [PCjs 5150 archive](https://www.pcjs.org/machines/pcx86/ibm/5150/rom/) identifies the revisions. Each decoded image contains 8,192 bytes. The dates below also appear as ASCII at file offset `1FF5h`. Hashes cover the decoded bytes, excluding the JSON5 wrapper and address comments.

| Image | Leading part number | SHA-256 |
| --- | --- | --- |
| [April 24, 1981](https://www.pcjs.org/machines/pcx86/ibm/5150/rom/bios/1981-04-24/PCBIOS-REV1.json5) | `5700051` | `a259306c47b43e14ef6378d7bdeff67331a2519d363bc36b3f354bc91a6874c8` |
| [October 19, 1981](https://www.pcjs.org/machines/pcx86/ibm/5150/rom/bios/1981-10-19/PCBIOS-REV2.json5) | `5700671` | `0932d30f91df12761e05bb0229508b4255329990e76264fdc8f1cdc3bf07c0e4` |

Map byte zero to `F000:E000`. The printed send block occupies `E7A6h` up to but excluding the receive entry `E7E8h`. Compare the two decoded slices `[0x7A6:0x7E8]`. The three-byte OR instruction starts at `E7BAh`, so its immediate operand is at `E7BAh + 2 − E000h = 07BCh`. The difference there agrees with the printed object bytes for April. The comparison gives no reason for the change and carries no claim about later machines or clones.

A second check concerns success. Follow lines 1591–1594 on A-23. The saved word goes into `CX`, then `CL` goes into `AL`. The previous line status was read into `AL` and gets overwritten. Despite the comment about status in `AH`, the observed successful return for the test character is `AX=0041h`. This is why the experiment records both the data-port write and the returned register.

## Evidence boundary

The two images are preservation copies. The port reads are controlled experimental inputs. The cable cases are reconstructions built from connector directions and software behavior. A physical test would additionally need to establish receiver levels, the actual cable connections, and the installed firmware. The article makes no claim about how often a real program lost a character.

Thanks to the PCjs, minus zero degrees, Infania and VT100.net maintainers for preserving the images and manuals, and to the Kermit Project for documenting the cable variants.
