# When one page meant a whole data set

Job 25 is printing at remote station 3. The operator wants the rest of the listing at the central installation. IBM's *HASP II Operator's Guide* gives the operator two commands to enter and a choice to make.[^route]

```text
$R PRT,JOB25,LOCAL
$I RM3.PR1
```

The first changes the route for normal print output. The second interrupts the work on printer 1 at station 3 and puts it back in the queue. A printer picking up the work backs up **one page** before continuing.[^interrupt]

The old paper is still at station 3. How can a different printer back up a page? And how much of the listing will the two piles have in common?

## Historical record

### What the printer knew about one line

Start with the IBM 1403, one of the local printers listed in the guide. IBM's 1969 manual for the 2821 control unit describes a buffered write on System/360. This gives us a concrete device example. The later OS/VS2 guide leaves the hardware at station 3 unspecified.[^local][^buffer]

A line travels through two quite different arrangements of characters. In storage the program has them in column order. In the printer, type moves sideways past a row of hammers. To print a character, a hammer presses the form against the moving type at the right instant. The control unit can finish taking the line from storage before that work begins.[^buffer]

| Event on this write | What the 2821 can report |
| --- | --- |
| The channel stops sending bytes or the print buffer fills | Channel end releases the transfer path. |
| The print cycle and any requested paper advance reach the device's completion point | Device end arrives with printer status. For a carriage move, IBM places this signal at the **beginning** of settling time. |
| A hammer check occurs | A write can finish with device end and unit check. The equipment-check sense bit covers a hammer check or a buffer parity check. |

These are signals at the control unit interface.[^buffer][^status] In a [System/360 command chain](why-channel-programs-needed-completion-status.md), the channel can act on an ordinary device end and start the next command without interrupting the CPU between lines. A unit check breaks that sequence.[^chain]

A forms jam appears elsewhere in the manual, among the causes of the *intervention required* sense bit. That list also includes an operator pressing Stop. Even the sense bit leaves a question for someone standing at the printer.[^status]

### How a listing acquired an address away from the printer

The [earlier batch workflow](../interaction/why-batch-processing-made-sense.md) staged output on tape for separate printing. The OS/VS2 HASP II Version 4.1 *User's Guide* offers a useful comparison within one system. A programmer had three ways to send output to a device.[^paths]

| Choice | Where the program's output goes | Who writes it to the final device |
| --- | --- | --- |
| Specify a device with `UNIT` | To the assigned device, if available | The program |
| Select an OS output class | To a temporary direct-access data set | The SVS output writer |
| Select a HASP output class | To the HASP spool device | HASP |

Follow the third path. As the job creates output data sets, HASP allocates tracks on a spool disk. The job's input and output have separate allocation maps. HASP can free the input space when execution ends and keep the output available for printing. The purge processor eventually reads the job's tables and returns its output tracks for reuse.[^tracks]

The queue also has to account for what is mounted on the printer. In automatic mode, HASP first searches the printer's eligible classes for work matching its current setup. An operator can also restrict selection to a specified setup. Such a printer can sit idle with work still queued. On a 1403, even the `FCB` parameter could request a particular physical carriage control tape. A setup mismatch requiring intervention stops processing while an operator handles the console request.[^setup]

Once a printer takes the work, the print processor reads spool buffers and builds a channel command word (CCW) for each output record. A chain can run out of room for either of two reasons. The installation set a limit on the number of CCWs, or the processor ran out of records **in this buffer**. A chain can therefore end halfway down a page.[^loop]

The processor keeps another position for recovery. IBM describes spool track addresses and offsets into tables and buffers, and an update to the print/punch checkpoint element at every skip issued to the printer. A separate checkpoint processor copies the elements and writes checkpoint records on requests or timer expiry. An update in working storage alone tells us little about which checkpoint would survive a system failure.[^loop][^checkpoint]

### What the operator meant by a page

For Job 25, IBM offers three choices after changing the route. A fourth command, `$B`, lets the operator back up on the active printer itself.[^route][^verbs]

| Command | Current activity | What becomes available |
| --- | --- | --- |
| `$I` interrupt | Checkpoint and stop | Continue after backing up one page |
| `$E` restart | Stop | Start the unit of work again from its beginning |
| `$N` repeat | Keep printing | Another pass from the beginning of the unit of work |
| `$B` backspace | Reposition an active printer within its current data set | Resume there, bounded by the start of that data set |

The surprising detail is in the definition under `$I`. The guide also refers back to it for `$B`.[^interrupt]

- With a programmer-specified lines-per-page value of **zero**, the entire data set counts as a page.
- With a positive limit, a programmer's last page eject qualifies if it falls within that many lines. A skip to **any** carriage channel qualifies.
- With no programmer ejects and line limiting enabled, HASP uses its last skip to carriage channel 1.

A carriage channel here identifies a position for paper motion. The I/O channel carries commands and data. The 2821 manual lists twelve different skip destinations.[^buffer]

The programmer sees a different side of the same setting. The *User's Guide* describes `LINECT=0` on `/*JOBPARM` as a way to turn off automatic line limiting. Read together, the two guides show how a formatting decision can change the amount of work repeated after an interruption.[^overflow][^interrupt]

### Who decided whether the result was usable?

For local printing, the guide says the operating system attempts error recovery and issues messages. It also warns that printing can continue past permanent errors and asks operators to judge the severity. A spool read error gets separate treatment and can leave a termination message in the listing.[^local]

The installation could print clues right on the separator sheet. The guide assigns columns 19–22 to a start, continuation or end marker, 33–36 to the job number and 66–69 to the room number. The statistics line counts print lines **spooled during execution**. A person sorting the output could identify a continuation even though that count could never certify the contents of every sheet.[^local]

## Engineering reconstruction

Imagine sending only the unprinted suffix of Job 25 to the central printer. That saves repeat paper if the last remote line is legible, the operator knows exactly which line it is, and the recipient can join two fragments in the middle of a form. Restarting the entire unit of work relaxes those requirements at the cost of reproducing earlier output.

Keeping the spool records and a position among them gives the installation a third choice. The next printer can reproduce enough context to start at a known formatting boundary. Someone still has to reconcile overlapping copies. That tradeoff follows from the interfaces. The manuals give no measurements of paper saved or account of why the designers chose one page.

In particular, the guide's deliberate interruption, a warm start after system failure, and a local forms jam have different procedures. The example supplies no automatic rule mapping a jam to `$I`.

## Experiments

Run both from the repository root. The traces use synthetic inputs.

```bash
python experiments/channel-completion-boundaries/channel_completion.py
python experiments/hasp-page-replay/page_replay.py
```

The [channel trace](../../experiments/channel-completion-boundaries/) uses two storage areas to supply one line. Both runs exhaust the second byte count. Only one starts the following write. This is a constructed channel program, separate from the HASP loop described above.

The [replay model](../../experiments/hasp-page-replay/) interrupts a twelve-record listing after record 10. Assume every line so far is legible. The vertical bars mark programmer skips.

```text
remote    1 2 3 4 | 5 6 7 8 | 9 10
central                       9 10 11 12     LINECT=6
central   1 2 3 4 | 5 6 7 8 | 9 10 11 12     LINECT=0
```

The first central copy repeats two records. The second repeats ten. Both add the same two new records. Remove the program skips and restore the six-line limit, and the model's automatic skip after record 6 makes the overlap four records. These are counts of records. Calculating sheets would also require the form layout and paper movements.

## What this teaches us

There are three useful answers to “where did printing stop?” A channel can report how many bytes remain in a transfer. HASP can locate a record to send again. The operator can inspect the last legible line. Only the second position travels with the work to another printer.

## Sources and scope

The [source map](../references/hasp-printer-recovery-source-map.md) pairs printed pages with scan positions and identifies the later revisions in the HASP manuals. Thanks to the Bitsavers and VTDA preservation teams for making the manuals available, including the operator instructions and replacement pages that supply the recovery rules.

[^route]: IBM, *OS/VS2 HASP II Version 4 Operator's Guide*, GC27-6993-0, [pp. 46–47, remote routing example](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-6993-0_HASP_II_Version_4_Operators_Guide_Mar73.pdf#page=54).
[^interrupt]: IBM, *Operator's Guide*, [pp. 55–56, interrupt and backspace](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-6993-0_HASP_II_Version_4_Operators_Guide_Mar73.pdf#page=65).
[^local]: IBM, *Operator's Guide*, [pp. 47–48, printers, separators, statistics and errors](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-6993-0_HASP_II_Version_4_Operators_Guide_Mar73.pdf#page=55).
[^buffer]: IBM, *IBM 2821 Control Unit Component Description*, A24-3312-7, November 1969, [pp. 34–35, printing principles and commands](https://bitsavers.trailing-edge.com/pdf/ibm/2821/A24-3312-7_2821_Component_Descr_Nov69.pdf#page=34).
[^status]: IBM, *2821*, [pp. 36–38, printer status, sense bits and status combination 5](https://bitsavers.trailing-edge.com/pdf/ibm/2821/A24-3312-7_2821_Component_Descr_Nov69.pdf#page=36).
[^chain]: IBM, *System/360 Principles of Operation*, GA22-6821-8, November 1970, [p. 103, command chaining](https://vtda.org/docs/computing/IBM/Mainframe/Hardware/System/GA22-6821-8_System360PrinciplesOperation_Nov70.pdf#page=123).
[^paths]: IBM, *OS/VS2 HASP II Version 4 User's Guide*, GC27-0052-0, September 1976, [p. 11, writing output data sets](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-0052-0_HASP_II_Version_4_Users_Guide_Sep76.pdf#page=11).
[^tracks]: IBM, *OS/VS2 HASP II Version 4 Logic*, GY27-7255-0, [p. 3-25, allocation maps](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GY27-7255-0_HASP_II_Version_4_Logic_Sep76.pdf#page=87) and [p. 3-45, purge processor](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GY27-7255-0_HASP_II_Version_4_Logic_Sep76.pdf#page=107).
[^setup]: IBM, [*Operator's Guide*, p. 45](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-6993-0_HASP_II_Version_4_Operators_Guide_Mar73.pdf#page=53), [*User's Guide*, p. 15](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-0052-0_HASP_II_Version_4_Users_Guide_Sep76.pdf#page=15) and [*Logic*, p. 3-43](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GY27-7255-0_HASP_II_Version_4_Logic_Sep76.pdf#page=105).
[^loop]: IBM, *OS/VS2 HASP II Version 4 Logic*, GY27-7255-0, [pp. 3-40 to 3-42, print/punch processor](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GY27-7255-0_HASP_II_Version_4_Logic_Sep76.pdf#page=102).
[^checkpoint]: IBM, *Logic*, [pp. 2-20 to 2-21, checkpoint processor](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GY27-7255-0_HASP_II_Version_4_Logic_Sep76.pdf#page=38).
[^verbs]: IBM, *Operator's Guide*, [pp. 54–56, printer commands](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-6993-0_HASP_II_Version_4_Operators_Guide_Mar73.pdf#page=64).
[^overflow]: IBM, *User's Guide*, [p. 13, page overflow processing](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-0052-0_HASP_II_Version_4_Users_Guide_Sep76.pdf#page=13).
