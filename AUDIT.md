# Repository Coverage Audit

This is a structural audit of `computing-archaeology` after the manufacturing, materials, post-scaling, and speed-infrastructure expansions.

The repository now has **144 runnable constraint experiments** and unusually deep coverage of manufacturing. The main risk is no longer lack of material everywhere; it is **uneven depth**: some lower manufacturing layers have many articles while several central computing lineages still have no first-pass treatment.

This file separates three things that should not be confused:

1. **structural cleanup** — navigation or roadmaps that no longer describe the repository accurately;
2. **missing conceptual spine** — important historical layers with no defensible first treatment yet;
3. **source deepening** — topics already represented but still deserving better primary evidence or narrower studies.

## 1. Structural findings

### README and experiment coverage

The [README](README.md) now points to the [current index](INDEX.md) and the major manufacturing and speed tracks. The [experiment runner](tools/run_experiments.py) discovers the default paths directly from the tree.

### ROADMAP is useful but chronologically stale in places

The original milestones remain valuable because many of their `Still deepen` items are genuinely unfinished. But several lines became stale after the manufacturing expansion—for example, generic semiconductor fabrication/yield work is no longer an uncovered topic even though narrower primary-source deepening remains.

**Action:** preserve M0–M11 as the historical roadmap, but add later cross-track milestones and point future agents to this audit before interpreting an unchecked bullet as a blank topic.

### Root navigation should distinguish tracks from inventories

Recommended root roles:

- `README.md` — project thesis + short current map.
- `INDEX.md` — current track-level navigation.
- `ROADMAP.md` — historical milestones and research program.
- `AUDIT.md` — coverage gaps and prioritization.
- `MANUFACTURING-COMPLETION.md` — completion map for manufacturing/material/reliability work.
- `MANUFACTURING.md`, `MATERIALS.md`, `POST-SCALING.md`, `SPEED.md` — thematic track entrances.

## 2. P0 gaps — missing conceptual spine

These are the largest omissions discovered in the audit. They should be filled before adding many more highly specialized modern subtopics.

### P0-A — Semiconductor fabrication is missing the subtractive half

The repository is now strong on purity, oxidation, diffusion/implantation, lithography, deposition, CMP, materials, vacuum, and facilities, but it lacks a first-class history of **etching**.

Missing first treatments:

- wet chemical etching and selectivity;
- plasma etching;
- reactive-ion etching (RIE) and anisotropy;
- endpoint / selectivity / mask erosion;
- high-aspect-ratio etch and why vertical sidewalls became a scaling requirement;
- etch chamber conditioning and plasma damage.

Closely related missing process modules:

- epitaxy;
- dopant activation / furnace anneal / rapid thermal processing;
- wafer slicing, lapping, edge treatment and polishing;
- wafer thinning/backgrinding for packaging;
- critical-dimension / film-thickness / overlay metrology as a historical equipment industry, not only SPC in the abstract.

**Why this is P0:** a modern process flow cannot be explained as `deposit + lithography + CMP` without the repeated act of selectively removing material.

### P0-B — The memory story jumps over semiconductor memory

The repository goes very deep on delay lines, Williams tubes, drums, magnetic core, tape and disk, then later reaches HBM/HBM4. The bridge in the middle is largely missing.

**First treatment completed:**

- [SRAM/DRAM cell tradeoffs, 1T1C sensing/restoration/refresh, address multiplexing, FPM/EDO/SDRAM/DDR and cache hierarchy](docs/memory/why-semiconductor-ram-became-a-hierarchy.md);
- [mask ROM/PROM/EPROM/EEPROM -> Flash, erase blocks, remapping and wear](docs/memory/why-read-only-memory-kept-changing.md);
- [ECC, SECDED boundaries, scrubbing, layout and telemetry as statistical reliability infrastructure](docs/memory/why-ecc-became-memory-infrastructure.md);
- runnable [DRAM array](experiments/dram-array/) and [Flash erase](experiments/flash-erase/) constraint models;
- [source map](docs/references/semiconductor-memory-field-set.md) separating period evidence from reconstruction.

**Still deepen:** early SRAM cell-design primary literature; a tighter vendor-manual chronology for FPM and EDO; EEPROM's first commercial implementations; NOR/NAND product and controller histories; measured cache-hierarchy case studies; Chipkill/on-die ECC deployment history.

**Status:** the conceptual spine from core to ordinary semiconductor memory and onward to HBM now has a usable first treatment. Remaining work is source and case-study depth rather than a missing bridge.

### P0-C — Power delivery before the AI rack is almost absent

Recent rack power is covered, but ordinary computer power history has no comparable spine.

Missing first treatments:

- transformer + rectifier + linear regulator supplies;
- why switching power supplies became attractive;
- transistorized regulators and power semiconductors;
- AT/ATX supply conventions;
- motherboard point-of-load regulation;
- VRM evolution as CPU voltage fell and current rose;
- multiphase buck conversion;
- decoupling capacitors, package inductance and transient response;
- power sequencing, reset and power-good signals;
- battery-backed RTC/CMOS state.

**Why this is P0:** every logic family assumes a power-distribution system that the architecture diagram usually erases.

### P0-D — Clock and timing infrastructure

[Apple II speaker timing](docs/interaction/what-did-the-apple-ii-bell-return.md) follows a software delay loop from the Monitor into two ProDOS utilities. The [bus trace](experiments/apple-ii-bell/) checks each access and the flag used by the caller.

[IBM AT power-on diagnostics](docs/architecture/how-the-at-timed-its-own-error-beep.md) use the refresh indication to check speed and time a warning. The [two-ROM experiment](experiments/at-refresh-beep/) isolates a change to one end of the accepted range.

[IBM PC timekeeping](docs/architecture/why-the-floppy-driver-kept-the-date.md) follows a crystal-derived clock through the 8253 to refresh requests, BIOS ticks and MS-DOS date handling. The [experiment](experiments/pc-midnight/) reproduces the rollover boundary. Oscillator design and clock distribution remain open.

Missing first treatments:

- electromechanical timing and rotating-machine timing references;
- crystal oscillators;
- clock generators and frequency multiplication;
- PLL/DLL;
- clock trees and skew;
- jitter and timing margins;
- synchronous versus asynchronous design pressure;
- clock gating and the power cost of distributing time;
- spread-spectrum clocks as EMI engineering.

**Why this is P0:** a synchronous computer is a distributed timing machine. The clock is one of its largest hidden physical infrastructures.

### P0-E — Networking has almost no historical foundation

The repository now contains modern AI collective offload, but almost none of the historical network substrate that made it intelligible.

Missing first treatments:

- store-and-forward / message switching / packet switching;
- ARPANET IMP architecture;
- Ethernet coax, collision domains and CSMA/CD;
- repeaters, bridges and switches;
- TCP/IP layering and the end-to-end argument as engineering constraints;
- routing tables and router hardware;
- ARP and local-link address resolution;
- DNS hierarchy, caching and anycast evolution;
- NICs, DMA, checksum offload, RSS and later SmartNIC/DPU evolution;
- twisted pair / magnetics / PHY autonegotiation;
- Wi-Fi as shared-medium radio rather than `wireless Ethernet`.

**Why this is P0:** the project currently has a striking chronological hole from teletypes/modems-in-passing to contemporary high-speed AI fabrics.

## 3. P1 gaps — forgotten infrastructure that should be recovered next

### P1-A — Mainframe I/O and the printer queue

First treatments cover [offline tape staging](docs/interaction/why-batch-processing-made-sense.md), [System/360 channel programs](docs/io/why-channel-programs-needed-completion-status.md) and [IBM 1403 line printing, HASP spool selection and recovery](docs/io/when-one-page-meant-a-whole-data-set.md).

Still deepen:

- selector and multiplexer channel implementations;
- programmed I/O versus DMA versus channel processors;
- site records of printer utilization, forms changes and handling of partial output;
- interrupt controllers and I/O scheduling as hardware/software boundaries.

This would pair naturally with the existing UNIBUS/DMA work: mainframes and minicomputers solved the `CPU should not babysit every byte` problem differently.

### P1-B — Serial interfaces, modem control and current loop

[The character the IBM PC never sent](docs/io/why-the-first-pc-could-miss-a-serial-timeout.md) covers RS-232 terminal and modem roles, data and control pins, null modems, 20 mA options, the 8250 divider and two BIOS revisions. The [timeout experiment](experiments/pc-serial-timeout/) includes a dependency-free model and a separate instruction-level check against preserved images.

Still deepen:

- Model 33 current loop circuits and service practice;
- Bell modem lineage and Hayes command processing;
- serial driver APIs, later UART buffering and the survival of modem control lines.

**Partial first treatment:** [56k digital modem topology and D-Modem preservation lead](docs/interaction/why-56k-modems-needed-a-digital-end.md) covers the V.34 → V.90/V.91/V.92 transition, PCM bearer constraints and a proposed reproduction experiment. Period ISP equipment and independently measured modem experiments remain open.

### P1-C — Disk and removable-media geometry after RAMAC 

**Partial comparative treatment:** [storage media coexistence and archival dependency chains](docs/memory/why-storage-media-coexist.md) adds a mechanism/workload map covering removable magnetic and optical media, flash, bubble memory, Optane, tape archival deployment, and glass/DNA research. It does not close the device-specific geometry, controller, interface or period-source gaps listed below.

[Floppy media checks](docs/memory/why-a-matching-floppy-serial-meant-unknown.md) follow a drive change indication through BIOS status, MS-DOS volume identification and buffer handling. The [experiment](experiments/floppy-media-check/) includes optional checks against three reassembled source excerpts.

[Floppy sector order](docs/memory/why-floppy-sector-zero-could-mean-one.md) covers CP/M translation, MS-DOS track requests and the IBM AT controller interface. The [experiment](experiments/floppy-sector-order/) separates physical interleave from software request order and tests the DOS call sequence.

Still missing:

- tracks, heads, cylinders and sectors as software-visible geometry;
- measured floppy timing, gap lengths, head switches and track-to-track skew;
- bad-sector tables / sparing;
- seek scheduling;
- zone-bit recording;
- CHS -> LBA abstraction;
- controller intelligence;
- ST-506 / SCSI / IDE-ATA / SATA transitions;
- SSD/Flash translation layers as the later version of `physical geometry hidden below logical blocks`.

### P1-D — The personal-computer compatibility stack

PC BIOS case studies cover [serial status](docs/io/why-the-first-pc-could-miss-a-serial-timeout.md) and [timer and date compatibility](docs/architecture/why-the-floppy-driver-kept-the-date.md). The [clock source map](docs/references/pc-midnight-source-map.md) compares the board drawing, firmware and DOS consumers. [Floppy DMA on the AT](docs/architecture/why-floppy-dma-stopped-at-64k.md) connects the page register to the boundary check and DOS retry path. The [experiment](experiments/floppy-dma-boundary/) includes a ROM trace and reassembled DOS excerpts.

[Commodore 1541 directory listings](docs/io/why-list-4-missed-five-commodore-files.md) follow disk metadata through the drive formatter and the C64 BASIC interpreter. The [ROM experiment](experiments/1541-directory/) supplies the serial transport.

[Eight queens in a floppy drive](docs/io/eight-queens-in-a-1541.md) follows the 1541 command interpreter into a new [one-page 6502 program](experiments/1541-queens/). The trace assumes exclusive use of one buffer and omits interrupts and serial timing.

[Sharing eight queens between a C64 and its 1541](docs/io/when-the-c64-waited-for-its-drive.md) adds a [VICE serial-bus experiment](experiments/1541-team/) with interrupts, host timing and an early read request. Physical timing remains open.

[Two 1541s sharing a command](docs/io/how-two-1541s-heard-one-command.md) tests [three ways of launching work](experiments/1541-pair/) on a shared serial bus. The results cover two emulated drives with the same DOS revision.

[A C64 with four 1541s](docs/io/could-a-c64-keep-four-drives-busy.md) extends the [timing comparison](experiments/1541-four/) to five processors. Electrical loading and timing on a physical chain remain open.

[Painting the Mandelbrot set](docs/io/painting-mandelbrot-with-four-1541s.md) tests [two ways to collect the pixels](experiments/1541-mandelbrot/). Period reports document single-drive rendering. The four-drive program is a new reconstruction.

[Life on a C64 and four 1541s](docs/io/can-a-glider-cross-a-serial-cable.md) tests [repeated communication between generations](experiments/1541-life/). The PET precedent is documented separately from the new four-drive design.

[Floppy motor startup](docs/architecture/how-long-did-ibm-wait-for-a-floppy-motor.md) compares the published retry advice and minimum waits with [five IBM ROM traces](experiments/floppy-motor-wait/). This covers firmware policy and shared shutdown timing. Physical acceleration, retries on real media and other vendors remain open.

Missing first treatments:

- Intel 4004 / 8008 / 8080 and Z80;
- Altair and the S-100 bus;
- IBM PC bus -> ISA;
- BIOS compatibility across vendors and machine generations;
- DMA arbitration, word-channel programming and interrupt controller behavior beyond timer and refresh paths;
- PC/AT keyboard controller;
- A20 gate;
- conventional/expanded/extended memory constraints;
- CGA/MDA/EGA/VGA and especially VGA text mode as a compatibility fossil;
- PCI and plug-and-play as later bus/ecosystem transitions.

### P1-E — Passive components are almost invisible

A computer is not built from active devices alone.

Missing first treatments:

- resistors and resistor networks;
- electrolytic/tantalum/ceramic capacitors;
- MLCC scaling and DC-bias effects;
- inductors and transformers;
- ferrites / beads for EMI suppression;
- connector magnetics;
- crystal resonators;
- component tolerances, aging and derating;
- why surface-mount passive components became so small and numerous.

### P1-F — Packaging end-of-line / OSAT process flow

The repository has rich packaging materials and reliability coverage but less of the ordinary factory sequence between finished wafer and shipped component.

Missing first treatments:

- wafer probe -> wafer thinning -> dicing/singulation;
- die attach;
- wire bond / flip-chip assembly as production flows;
- molding / encapsulation;
- trim-and-form;
- marking;
- package-level burn-in/final test;
- tray/tube/tape-and-reel handling;
- OSAT economics, qualification and traceability.

## 4. P2 gaps — software and human interfaces

These matter to a full computing archaeology but can follow the hardware/infrastructure holes above.

### Software toolchain

- assemblers and symbolic addresses;
- linkers/loaders;
- compiler history as a machine-cost response;
- relocatable object formats;
- dynamic linking beyond the Multics case;
- debugging hardware and software;
- microcode and writable control stores.

### Files and databases

- file systems from tape/disk geometry;
- directories, allocation and free-space management;
- journaling / crash consistency;
- indexed files and B-trees;
- database buffer pools and storage hierarchy.

### Displays, keyboards, mice and printing

[Sinclair ZX81 display files](docs/interaction/what-did-a-blank-line-save-on-the-zx81.md) connect variable-length text rows with raster timing and memory moves. The [two-ROM trace](experiments/zx81-display-file/) covers the central text area.

**Partial first treatment:** [inorganic thin-film EL displays and the ALE/ALD manufacturing bridge](docs/interaction/why-thin-film-electroluminescent-displays-mattered.md) covers portable-computer display constraints and one cross-industry process lineage. Period panel manuals, color EL, LCD/plasma transitions, and the broader display spine remain open.

- line printer mechanisms beyond the [buffered 1403 example](docs/io/when-one-page-meant-a-whole-data-set.md);
- CRT raster scanning versus vector displays;
- framebuffer memory;
- character generators;
- keyboard matrices and scan codes;
- mouse/pointing-device lineage;
- graphics terminals;
- GPU/framebuffer evolution as memory-bandwidth history.

## 5. Already covered — do not accidentally reopen as blank work

Before proposing a new field set, agents should check the existing track entrances. The following are **not** blank topics anymore:

- semiconductor purity / crystal growth / wafer scaling;
- planar process and lithography history;
- masks, overlay, EUV, High-NA and EUV stochastic pressure;
- implant, process control, ATE, probe and burn-in;
- cleanroom / UPW / gas / vacuum / abatement;
- photoresist, CMP, thin-film precursors and target materials;
- copper interconnect, barriers, tungsten contacts, low-k/high-k;
- PCB stack materials, SMT, microvias and surface finishes;
- packaging, wire bonds, flip-chip, underfill, TIM and advanced packaging;
- TDDB / hot-carrier / BTI / electromigration / solder fatigue / moisture / whiskers;
- FinFET / GAA / forksheet / CFET / backside power;
- HBM / HBM4, interposers, hybrid bonding and chiplets;
- PAM4/FEC, retimers, 224G/448G channel pressure and CPO;
- rack busbars, 800 VDC, cold plates, CDU/coolant chemistry;
- in-network collective offload.

These should be **deepened**, not rediscovered from scratch.

## 6. Recommended next integrated field sets

Do not return to tiny one-topic PRs. The cleanest next program is:

### Field Set A — The missing semiconductor process middle

Etch + epitaxy + anneal/RTP + wafer preparation + process metrology.

### Field Set B — From magnetic core to HBM

SRAM + DRAM + sense/refresh + SDRAM/DDR + ROM/EEPROM/Flash + cache/ECC.

### Field Set C — Power and time

Power supplies + VRMs + decoupling + crystal oscillators + PLL/DLL + clock trees/jitter.

### Field Set D — I/O becomes infrastructure

The [channel trace](experiments/channel-completion-boundaries/) and [page replay model](experiments/hasp-page-replay/) cover transfer status and interrupted output. See the [System/360 source map](docs/references/system360-channel-completion-source-map.md) and [printer and HASP source map](docs/references/hasp-printer-recovery-source-map.md).

The [serial source map](docs/references/pc-serial-timeout-source-map.md) connects terminal wiring to BIOS calls. Interrupt and DMA evolution, later serial drivers and Bell modem history remain open.

### Field Set E — Storage geometry gets hidden

Floppy/interleave + HDD CHS/sectors/bad blocks + controllers + LBA + SCSI/IDE/SATA + FTL/SSD.

### Field Set F — The compatibility PC

4004/8080/Z80 + Altair/S-100 + IBM PC/ISA + BIOS + support chips + A20 + VGA.

### Field Set G — Networking before the AI fabric

Packet switching + ARPANET IMP + Ethernet + switching + TCP/IP + routing + DNS + NIC/offload.

These seven sets repair the largest chronological and systems-level holes before the repository pushes much further into contemporary accelerator infrastructure.

## 7. Audit rule for future agents

Before adding a new article:

1. search the repository for the mechanism, not only the product name;
2. check `README.md`, `INDEX.md`, `ROADMAP.md`, `MANUFACTURING-COMPLETION.md`, `POST-SCALING.md`, `SPEED.md`, and this file;
3. decide whether the task is a **blank first treatment** or **source deepening**;
4. prefer coherent field sets that close a dependency chain;
5. update navigation in the same PR;
6. never leave a completed topic described as future work;
7. keep historical record, engineering reconstruction and experiment distinct.

> **The repository is now deep enough that its next danger is not forgetting everything. It is forgetting the middle.**
