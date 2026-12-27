# The character the IBM PC never sent

A program asks the IBM PC BIOS to send the letter `A`. The call returns. The program tests the documented timeout bit, finds it clear and moves on to `B`.

Did the serial port ever see the `A`?

In one path through the April 1981 BIOS, **the processor never writes the character to the adapter**. A single byte differs on that path in the October revision. To see why the difference matters, follow a wire from the cable through the serial chip to the instruction that reports failure.

## Historical record

### Two transmitters on pin 2

A terminal and a modem have complementary jobs on an RS-232 link. In the vocabulary of the interface, the terminal is data terminal equipment (DTE) and the modem is data communication equipment (DCE). A computer acting as a terminal can take the same end of the cable as a physical terminal.[^cables]

Compare the basic DEC VT100 in its 1980 technical manual with IBM's 1981 Asynchronous Communications Adapter in voltage mode. Both send on pin 2 of the 25-pin connector. Plugging them together pin for pin would connect two transmitters.[^dec][^ibm]

| Pin | Signal at these DTEs | Direction at the terminal end |
| --- | --- | --- |
| 2 / 3 | Transmitted data (TXD) / received data (RXD) | Out / in |
| 7 | Signal ground | Common reference |
| 4 / 5 | Request to send (RTS) / clear to send (CTS) | Out / in |
| 20 / 6 | Data terminal ready (DTR) / data set ready (DSR) | Out / in |
| 8 / 22 | Carrier detect (DCD) / ring indicator (RI) | Both in |

Cross the data pair and provide a common signal reference. That answers the question of which receiver hears which transmitter. The remaining pins pose a second question. **Whose permission does the transmitter need?**

DEC says the basic VT100 keeps RTS and DTR asserted while powered and ignores CTS, DSR, carrier detect and ring indication. Its circuitry still lets the processor read modem signals. The technical manual describes how the basic terminal programs the interface at power-up.[^dec]

Even the electrical medium was a choice. The VT100's optional 20 mA current loop could operate passively, with the other end supplying current, or actively, supplying current itself. DEC specifies optical isolation in passive mode. IBM provided a jumper to select voltage or current loop and assigned the latter its own contacts on the same connector. The table above covers the voltage interface only.[^loop]

### What IBM left to software

IBM's adapter uses an INS8250, a universal asynchronous receiver/transmitter (UART). It handles the start bit, data bits, optional parity and stop interval. Its programmable divider turns the board clock into a timing reference at sixteen times the signaling rate. For the 9,600 setting, the manual's divisor table and the BIOS initialization table agree.[^baud]

```text
1,843,200 Hz / 12 = 153,600 Hz
  153,600 Hz / 16 =   9,600 symbols per second
```

That division can be exactly right while the transmitter sits idle. IBM assigns pacing and control signal handling to system software. The BIOS implements one such policy in its `INT 14h` service. A program driving the registers itself could make other choices.[^policy]

The send service takes `AH=01h`, the character in `AL` and the port index in `DX`. Assume the first port exists at `3F8h` and initialization has cleared the divisor latch access bit. Read the instructions down the page, following the address in `DX`.[^listing][^registers]

| Step | Port | BIOS action | What it learns |
| --- | --- | --- | --- |
| 1 | `3FCh` | Write `03h` to modem control | The PC has asserted DTR and RTS. |
| 2 | `3FEh` | Poll modem status with `20h` | Has the data set asserted DSR? |
| 3 | `3FEh` | Poll modem status with `10h` | Has it asserted CTS? |
| 4 | `3FDh` | Poll line status with `20h` | Is there room in the transmit holding register? |
| 5 | `3F8h` | Write the character | The UART has been given a byte. |

Steps 2 and 4 use the same mask on **different registers**. DSR can be missing while the entire local transmitter is empty. Conversely, the holding register can become empty while the shift register is still sending the previous character. IBM gives the latter its own indicator, bit 6 of line status.[^registers]

### A missing suffix in the listing

On printed page A-21, IBM says a failed send sets bit 7 of `AH`. Turn to A-22 and compare the object code column on two adjacent exits. The assembly listing prints a bare `80` on the first and `80H` on the second.[^listing]

| Wait exhausted | Listing line | Instruction offset | Printed operand | Encoded mask |
| --- | --- | --- | --- | --- |
| DSR | 1566 | `E7BA` | `80` | `50h` = 80 decimal |
| CTS | 1576 | `E7C9` | `80H` | `80h` = 128 decimal |
| Holding register | 1587 | `E7D9` | `80H` | `80h` = 128 decimal |

The dispatch code decrements `AH` from one to zero before it saves `AX` for the send. On timeout it restores that saved value and ORs the mask into `AH`. The first mask sets bits 6 and 4. It leaves bit 7 clear. These bits came from a constant, so reading them as evidence of a real break on the wire would compound the mistake.[^listing]

Was the printed listing accurate? The preserved firmware lets us check. In PCjs's preserved 8 KiB images, the byte at file offset `07BCh` is `50h` for April 24 and `80h` for October 19. It is the only difference **within the send block** from `E7A6h` through `E7E7h`. Other parts of the images differ. The [source map](../references/pc-serial-timeout-source-map.md) gives the offset calculation and image identities.[^rom]

## Engineering reconstruction

### When a more elaborate cable buys a longer wait

Frank da Cruz's later Kermit cabling guide distinguishes a minimal data crossing, local jumpers and end-to-end control wiring. Apply those alternatives to the 1981 code as a thought experiment.[^cables]

- **Only the data pair and signal ground.** If the PC reads both unconnected control inputs as inactive, the first wait exhausts its count. The assumed readings matter. A cable diagram alone cannot specify the voltage at every disconnected receiver.
- **Local jumpers.** Feed the sender's own DTR back to DSR and RTS back to CTS. The BIOS supplies its own permission in step 1. Even a disconnected far end can appear ready.
- **Crossed controls.** Let the peer's DTR supply DSR and its RTS supply CTS. A powered basic VT100 supplies both. A second PC running the printed BIOS receive routine presents a different combination.

The receive routine writes `01h` to modem control, asserting DTR and clearing RTS. Suppose the receiving PC has done this and is waiting for data. The sending PC sees DSR but waits for CTS. The receiving PC can be waiting for exactly the byte that the sending PC cannot put on the line.[^receive]

This last result depends on the wiring, the two routines and their order of execution. It explains why a technician might keep two apparently similar cables at hand. The sources give no count of installations that encountered this pairing.

## Experiment

### Predict the return value

Run the [standard-library model](../../experiments/pc-serial-timeout/) from the repository root.

```bash
python experiments/pc-serial-timeout/serial_timeout.py
```

Each input stays constant for one call. The model skips the repeated reads and reports the first unsatisfied condition. The success case deliberately leaves carrier detect clear. The inspected send path never tests it.

### Run the preserved routine

The [optional verifier](../../experiments/pc-serial-timeout/verify/rom_trace.py) executes the two preserved send routines with Unicorn in 16-bit x86 mode. The harness supplies a port address, an interrupt return frame and synthetic status bytes. It observes the actual port accesses and returned registers. No ROM image is distributed here.

These results came from executing the verifier with `AX=0141h` and `DX=0`. Register and port values are hexadecimal. Read counts are decimal.

| Modem status | Line status | Modem reads | Line reads | April AX | October AX | Write to `3F8h` |
| --- | --- | ---: | ---: | --- | --- | --- |
| `10` | `60` | 65,536 | 0 | **`5041`** | **`8041`** | None |
| `20` | `60` | 65,537 | 0 | `8041` | `8041` | None |
| `30` | `00` | 2 | 65,536 | `8041` | `8041` | None |
| `30` | `60` | 2 | 1 | `0041` | `0041` | `41` |

In the last row the BIOS overwrites the line status in `AL` with the outgoing character. It leaves `AH` at zero, even though the status read was `60h`. The [source map](../references/pc-serial-timeout-source-map.md) traces the register changes.

The extra read in row two passes the DSR test before the CTS wait starts. Each wait initializes a 16-bit counter to zero. The loop decrements before testing, so a failed wait runs through all 65,536 counts. This is a count of polls. The experiment supplies no elapsed time for a physical PC.

Every row includes a write of `03h` to `3FCh`. An observer looking only for activity on the control lines could therefore see the same start to all four calls. Only the final row hands the character to the UART. None of the rows measures delivery to a remote application.

## What this teaches us

A caller following the documented bit test would treat the first and last April results alike. To tell them apart, watch the write to the data port. To find out whether the character left the machine, move the observation point again, to the serial line.

The [IBM printer case](when-one-page-meant-a-whole-data-set.md) follows a similar question in the other direction, from a completed transfer to a sheet of paper. Here the ambiguity begins before the transfer.

The same pair of ROMs underlies [Why the floppy driver had to keep the date](../architecture/why-the-floppy-driver-kept-the-date.md). There the two revisions agree, and the outcome depends on which program reads a status byte first.

## Sources

[^cables]: Frank da Cruz, Kermit Project, Columbia University, [“Serial Port and Modem Cables,” especially Figure II-6](https://www.columbia.edu/kermit/cable.html#x4), November 28, 2006. A later practitioner's guide to wiring alternatives.
[^dec]: Digital Equipment Corporation, *VT100 Series Technical Manual*, EK-VT100-TM-002, second edition, September 1980, [pp. 3-4 to 3-5](https://vt100.net/dec/ek-vt100-tm-002.pdf#page=46) and [§4.3.9, p. 4-28](https://vt100.net/dec/ek-vt100-tm-002.pdf#page=78).
[^ibm]: IBM, *Personal Computer Technical Reference*, 6025005, first edition, August 1981, [p. 2-147, connector signals](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=166).
[^loop]: DEC, [pp. 3-5 to 3-7](https://vt100.net/dec/ek-vt100-tm-002.pdf#page=47). IBM, [pp. 2-126 to 2-127](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=145).
[^baud]: IBM, [pp. 2-135 to 2-137, baud generator and Table 23](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=154), [pp. A-21 to A-22, initialization](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=214).
[^policy]: IBM, [pp. 2-123 to 2-126, adapter features, block diagram and frame format](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=142).
[^listing]: IBM, [pp. A-20 to A-23, lines 1410–1594](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=213). Compare [the two timeout operands on A-22](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=215).
[^registers]: IBM, [p. 2-125, Table 21](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=144), [p. 2-138, line status](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=157) and [pp. 2-142 to 2-145, modem control, status and transmit register](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=161).
[^rom]: PCjs Machines, [IBM PC ROMs, Model 5150](https://www.pcjs.org/machines/pcx86/ibm/5150/rom/), April 24 and October 19, 1981 images. See the source map for reproducible comparisons.
[^receive]: IBM, [p. A-23, lines 1598–1627](https://www.minuszerodegrees.net/manuals/IBM_5150_Technical_Reference_6025005_AUG81.pdf#page=216).
