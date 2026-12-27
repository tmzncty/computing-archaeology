# Repository Coverage Audit

Use this audit to choose the next question. The [index](INDEX.md) locates existing work and the [roadmap](ROADMAP.md) records the historical problems behind it. P0, P1 and P2 indicate priority. A topic keeps its ID after its first treatment so readers can find the evidence and the questions still open.

| Coverage | Current work |
|---|---|
| First treatments still needed | Selective etching (P0-A), ordinary computer power supplies (P0-C), clock distribution (P0-D), packet networks (P0-E) and passive components (P1-E) |
| Specific cases available | Mainframe I/O and print recovery (P1-A), serial ports and modems (P1-B), disk geometry (P1-C), PC compatibility (P1-D), package assembly and test (P1-F) |
| First treatment complete, sources to deepen | Semiconductor memory (P0-B), especially SRAM cells, FPM/EDO timing, EEPROM and Flash controllers |

## 1. Structural findings

### README and experiment coverage

The [experiment runner](tools/run_experiments.py) discovers the runnable experiments listed in the [research tree](INDEX.md). Each directory contributes one default Python entry point. For example, [the four-drive search](experiments/1541-four/) includes a portable board model and a separate VICE trace. Running the default suite exercises the model and recorded observations. Reproducing the emulated bus measurements requires the additional tools and inputs listed in the experiment.

<a id="roadmap-is-useful-but-chronologically-stale-in-places"></a>

### How to read the roadmap

The original M0–M11 milestones organize questions by historical problem. M12 and M13 extend the roadmap to manufacturing, reliability and system performance. Several later studies contribute to more than one milestone. For example, [the IBM PC clock study](docs/architecture/why-the-floppy-driver-kept-the-date.md) belongs to both timing and removable-media history. Check the linked evidence before classifying a topic as uncovered.

### Root navigation should distinguish tracks from inventories

- [README](README.md) introduces the project and its method.
- [INDEX](INDEX.md) groups articles, experiments and case studies.
- [ROADMAP](ROADMAP.md) tracks the research program. This audit tracks gaps and priorities.
- [Manufacturing completion map](MANUFACTURING-COMPLETION.md) defines the scope of completed manufacturing, materials and reliability work.
- [Manufacturing](MANUFACTURING.md), [materials](MATERIALS.md), [post-scaling](POST-SCALING.md) and [speed](SPEED.md) provide the detailed track guides.

<a id="2-p0-gaps--missing-conceptual-spine"></a>

## 2. P0 priorities and progress

### P0-A — Semiconductor fabrication is missing the subtractive half

[Planar processing](docs/semiconductor/why-planar-processing-made-ic-manufacturing-repeatable.md) places etching in the process sequence. [Copper interconnect](docs/materials/why-copper-needed-barrier-seed-plating-and-cmp.md) explains why subtractive patterning became difficult, and [microSD stacking](docs/packaging/why-microsd-became-a-stacking-laboratory.md) identifies deep channels in 3D NAND. A dedicated history of selective removal still needs to cover

- wet chemical etching and selectivity;
- plasma etching;
- reactive-ion etching (RIE) and anisotropy;
- endpoint / selectivity / mask erosion;
- high-aspect-ratio etch and why vertical sidewalls became a scaling requirement;
- etch chamber conditioning and plasma damage.

Adjacent work has starting points in [epitaxial reactors](docs/manufacturing/why-equipment-vendors-became-part-of-the-process.md), [annealing after implantation](docs/semiconductor/why-ion-implantation-made-doping-programmable.md) and [in-line process control](docs/manufacturing/why-process-control-became-a-product-feature.md). Open questions include

- how epitaxial reactor design evolved and what changed when dopant activation moved from furnace anneals to rapid thermal processing
- how wafer preparation combined slicing, lapping, edge treatment and polishing
- how packaging changed thinning and backgrinding requirements
- how critical-dimension, film-thickness and overlay metrology developed as equipment industries

<a id="p0-b--the-memory-story-jumps-over-semiconductor-memory"></a>

### P0-B — Semiconductor memory from core to HBM

**First treatment complete.** The articles connect [magnetic core](docs/memory/why-core-memory-was-worth-weaving.md) to ordinary semiconductor memory and [HBM](docs/memory/why-hbm-moved-memory-beside-the-processor.md).

- [SRAM/DRAM cell tradeoffs, 1T1C sensing/restoration/refresh, address multiplexing, FPM/EDO/SDRAM/DDR and cache hierarchy](docs/memory/why-semiconductor-ram-became-a-hierarchy.md);
- [mask ROM/PROM/EPROM/EEPROM -> Flash, erase blocks, remapping and wear](docs/memory/why-read-only-memory-kept-changing.md);
- [ECC, SECDED boundaries, scrubbing, layout and telemetry as statistical reliability infrastructure](docs/memory/why-ecc-became-memory-infrastructure.md);
- runnable [DRAM array](experiments/dram-array/) and [Flash erase](experiments/flash-erase/) constraint models;
- [source map](docs/references/semiconductor-memory-field-set.md) separating period evidence from reconstruction.

**Open evidence.** Look for early SRAM cell-design papers, vendor timing manuals for FPM and EDO, early commercial EEPROM implementations, NOR/NAND products and controller histories, measured cache studies and deployment evidence for Chipkill and on-die ECC.

### P0-C — Power delivery before the AI rack is almost absent

The [rack power study](docs/power/why-ai-racks-made-power-delivery-a-geometry-problem.md) and [backside power study](docs/power/why-backside-power-moved-the-wires-under-the-transistors.md) examine distribution at different scales. The development of a conventional computer supply from the mains input to the board and its loads remains open.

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

[IBM PC timekeeping](docs/architecture/why-the-floppy-driver-kept-the-date.md) follows a crystal-derived clock through the 8253 to refresh requests, BIOS ticks and MS-DOS date handling. The [experiment](experiments/pc-midnight/) reproduces the rollover boundary.

The [UNIBUS study](docs/architecture/why-unibus-made-a-small-computer-an-ecosystem.md) covers asynchronous transfers. The [retimer study](docs/interconnect/why-retimers-became-active-channel-infrastructure.md) introduces clock recovery on a modern link.

Open work on timing sources and distribution includes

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

The [teletypes](docs/interaction/why-terminals-were-teletypes.md) and [digital modem](docs/interaction/why-56k-modems-needed-a-digital-end.md) studies cover telephone access. [Collective offload](docs/networking/why-ai-networks-started-computing-the-collective.md) covers computation in modern networks. The history of packet forwarding between those endpoints remains open.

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

The [four-drive serial bus](docs/io/could-a-c64-keep-four-drives-busy.md) supplies a local example of a shared medium. Its addressing and timing measurements do not establish how a routed network operates.

## 3. P1 gaps — forgotten infrastructure that should be recovered next

### P1-A — Mainframe I/O and the printer queue

First treatments cover [offline tape staging](docs/interaction/why-batch-processing-made-sense.md), [System/360 channel programs](docs/io/why-channel-programs-needed-completion-status.md) and [IBM 1403 line printing, HASP spool selection and recovery](docs/io/when-one-page-meant-a-whole-data-set.md).

Still deepen:

- selector and multiplexer channel implementations;
- programmed I/O versus DMA versus channel processors;
- site records of printer utilization, forms changes and handling of partial output;
- interrupt controllers and I/O scheduling as hardware/software boundaries.

The [UNIBUS study](docs/architecture/why-unibus-made-a-small-computer-an-ecosystem.md) and [shared bus experiment](experiments/shared-bus/) provide a minicomputer comparison for bus mastering and arbitration.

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

The [RAMAC study](docs/memory/why-disk-made-random-access-a-business-feature.md) introduces file geometry. The [Flash experiment](experiments/flash-erase/) tracks logical pages through erase and relocation. The [MFlashKV case](docs/memory/mflashkv-accelerator-driven-storage.md) describes contemporary accelerator access to NVMe queues. The controller history between these cases remains incomplete.

Open questions include

- how hard-disk controllers exposed tracks, heads, cylinders and sectors to software, then translated CHS requests and adopted LBA
- measured floppy timing, gap lengths, head switching and track-to-track skew beyond the current interleave model
- bad-sector tables, sparing, seek scheduling and zone-bit recording
- how controller responsibilities changed across ST-506, SCSI, IDE/ATA and SATA
- how shipping SSD controllers implemented Flash translation, reclamation and recovery after power loss

### P1-D — The personal-computer compatibility stack

The [6502 study](docs/architecture/why-the-6502-was-designed-backward-from-price.md) covers processor cost and the [UNIBUS study](docs/architecture/why-unibus-made-a-small-computer-an-ecosystem.md) covers peripheral compatibility in a minicomputer family. The S-100 and IBM PC bus histories remain open.

PC BIOS case studies cover [serial status](docs/io/why-the-first-pc-could-miss-a-serial-timeout.md) and [timer and date compatibility](docs/architecture/why-the-floppy-driver-kept-the-date.md). The [clock source map](docs/references/pc-midnight-source-map.md) compares the board drawing, firmware and DOS consumers. [Floppy DMA on the AT](docs/architecture/why-floppy-dma-stopped-at-64k.md) connects the page register to the boundary check and DOS retry path. The [experiment](experiments/floppy-dma-boundary/) includes a ROM trace and reassembled DOS excerpts.

[Floppy motor startup](docs/architecture/how-long-did-ibm-wait-for-a-floppy-motor.md) compares the published retry advice and minimum waits with [five IBM ROM traces](experiments/floppy-motor-wait/). This covers firmware policy and shared shutdown timing. Physical acceleration, retries on real media and other vendors remain open.

**Commodore serial I/O.** Seven studies progress from directory formatting to repeated communication among five processors. Physical drive timing and electrical loading on a multi-drive chain remain open.

| Question and study | What the experiment checks |
|---|---|
| [How does a directory become a BASIC program?](docs/io/why-list-4-missed-five-commodore-files.md) | [Two-processor ROM trace](experiments/1541-directory/) with a simulated byte stream |
| [Can one drive solve eight queens?](docs/io/eight-queens-in-a-1541.md) | [A program in one sector buffer](experiments/1541-queens/) with interrupts and bus timing omitted |
| [When does the C64 wait?](docs/io/when-the-c64-waited-for-its-drive.md) | [VICE serial transfers](experiments/1541-team/) with interrupts and an early read request |
| [How can two drives hear one command?](docs/io/how-two-1541s-heard-one-command.md) | [Three launch methods](experiments/1541-pair/) with the same DOS revision in both emulated drives |
| [How much work can four drives share?](docs/io/could-a-c64-keep-four-drives-busy.md) | [Timing comparisons](experiments/1541-four/) from one to five processors |
| [What does collecting pixels cost?](docs/io/painting-mandelbrot-with-four-1541s.md) | [Two collection strategies](experiments/1541-mandelbrot/) in a new four-drive program alongside reports of single-drive rendering |
| [Can a glider cross a strip boundary?](docs/io/can-a-glider-cross-a-serial-cable.md) | [Exchange between generations](experiments/1541-life/) in a new four-drive design with a separate PET precedent |

Open PC compatibility work includes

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

The [surface-mount study](docs/pcb/why-surface-mount-changed-the-board-factory.md) describes board assembly, and the [solder paste study](docs/pcb/why-solder-paste-became-a-printable-material.md) reaches individual joints. The electrical and manufacturing history of the components themselves remains open.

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

Existing studies cover [wafer probe and burn-in](docs/manufacturing/why-probe-and-burn-in-screened-a-population.md), [wire bonding](docs/packaging/why-wire-bonds-failed-in-strange-colors.md), [flip-chip assembly](docs/packaging/why-flip-chip-shortened-the-interconnect.md) and [screening economics](experiments/screening-tradeoff/). A factory history still needs to follow a part through outsourced semiconductor assembly and test (OSAT).

- Connect wafer probe records to thinning, dicing and singulation.
- Trace die attach, wire bonding or flip-chip assembly, molding and encapsulation as a production sequence.
- Document trim-and-form, marking, package-level burn-in and final test.
- Follow tray, tube and tape-and-reel handling through shipment.
- Establish the economics, qualification requirements and traceability obligations at each handoff.

## 4. P2 gaps — software and human interfaces

These matter to a full computing archaeology but can follow the hardware/infrastructure holes above.

### Software toolchain

[Bootstrapping](docs/interaction/why-booting-started-with-switches.md) covers early loaders. [Multics](case-studies/multics/when-a-computer-became-a-utility.md) explains dynamic linking, and [GosFAP](case-studies/gosfap/why-a-software-fund-was-not-a-software-ecosystem.md) covers software distribution and reuse. The following engineering histories remain open.

- assemblers and symbolic addresses;
- linkers/loaders;
- compiler history as a machine-cost response;
- relocatable object formats;
- dynamic linking beyond the Multics case;
- debugging hardware and software;
- microcode and writable control stores.

### Files and databases

[Multics](case-studies/multics/when-a-computer-became-a-utility.md) introduces hierarchical files. The [1541 directory trace](docs/references/1541-directory-source-map.md) follows directory entries and free counts into a listing. The remaining questions concern how systems create, update, index and recover those structures.

- file systems from tape/disk geometry;
- directories, allocation and free-space management;
- journaling / crash consistency;
- indexed files and B-trees;
- database buffer pools and storage hierarchy.

### Displays, keyboards, mice and printing

[Sinclair ZX81 display files](docs/interaction/what-did-a-blank-line-save-on-the-zx81.md) connect variable-length text rows with raster timing and memory moves. The [two-ROM trace](experiments/zx81-display-file/) covers the central text area.

**Partial first treatment:** [inorganic thin-film EL displays and the ALE/ALD manufacturing bridge](docs/interaction/why-thin-film-electroluminescent-displays-mattered.md) covers portable-computer display constraints and one cross-industry process lineage. Period panel manuals, color EL, LCD/plasma transitions, and the broader display spine remain open.

- line printer mechanisms beyond the [buffered 1403 example](docs/io/when-one-page-meant-a-whole-data-set.md);
- CRT raster scanning versus vector displays
- framebuffer organization and memory bandwidth beyond the [C64 bitmap layout](docs/references/1541-mandelbrot-source-map.md)
- character generators;
- keyboard matrices and scan codes;
- mouse/pointing-device lineage;
- graphics terminals;
- GPU/framebuffer evolution as memory-bandwidth history.

## 5. Already covered — do not accidentally reopen as blank work

Use the track guides for the extent of each first treatment. Topics with available articles and runnable experiments include

- semiconductor memory organization and Flash erase granularity
- System/360 channel completion, IBM 1403 buffering and HASP print recovery
- selected PC BIOS, serial port, diskette, DMA and timer behaviors
- Commodore drive commands, serial timing and cooperative computation in emulation
- Apple II speaker timing and ZX81 text display storage

The [manufacturing completion map](MANUFACTURING-COMPLETION.md), [post-scaling guide](POST-SCALING.md) and [speed guide](SPEED.md) also document first treatments across the following areas.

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

## 6. Recommended next integrated field sets

The seven sets below group open questions with the evidence available for each.

### Field Set A — The missing semiconductor process middle

Start with selective etching. Follow P0-A for dedicated equipment histories of epitaxy, implant annealing, wafer preparation and process metrology.

### Field Set B — From magnetic core to HBM

The [semiconductor memory source map](docs/references/semiconductor-memory-field-set.md) records the first treatment. Follow P0-B for source gaps. The [DRAM array](experiments/dram-array/) and [Flash erase](experiments/flash-erase/) models provide repeatable baselines for later comparisons with measured devices.

### Field Set C — Power and time

Connect ordinary supplies, VRMs and decoupling to the existing clock and timing cases in P0-D. Oscillators, PLLs, DLLs, clock trees and jitter still need dedicated treatments.

### Field Set D — I/O becomes infrastructure

The [channel trace](experiments/channel-completion-boundaries/) and [page replay model](experiments/hasp-page-replay/) cover transfer status and interrupted output. See the [System/360 source map](docs/references/system360-channel-completion-source-map.md) and [printer and HASP source map](docs/references/hasp-printer-recovery-source-map.md).

The [serial source map](docs/references/pc-serial-timeout-source-map.md) connects terminal wiring to BIOS calls. Interrupt and DMA evolution, later serial drivers and Bell modem history remain open.

### Field Set E — Storage geometry gets hidden

The [floppy sector study](docs/references/floppy-sector-order-source-map.md) already covers interleave and software-visible sector numbers. The next step is to trace hard-disk geometry, bad blocks and address translation through controller interfaces, then compare these with SSD mapping and reclamation.

### Field Set F — The compatibility PC

Use the PC BIOS cases in P1-D to investigate what compatible systems had to reproduce. Early microprocessors, Altair and S-100, the IBM PC bus and ISA, support chips, A20 and video hardware remain open.

### Field Set G — Networking before the AI fabric

Follow a message through packet switching, the ARPANET IMP, Ethernet and TCP/IP. Routing, DNS, local switching and NIC offload are separate open questions in P0-E.

## 7. Audit rule for future agents

When planning an article, use these checks.

1. Search for the mechanism as well as the product name.
2. Check the README, index, roadmap, track guides and this audit.
3. Distinguish a first treatment, a missing link between existing cases and a deeper source study.
4. Prefer related questions that explain a dependency across systems.
5. Update navigation in the same PR.
6. Record which part is complete and retain the questions still open.
7. Keep historical record, engineering reconstruction and experiment distinct.
