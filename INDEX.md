# Current Repository Index

`computing-archaeology` has grown beyond a single linear README. This file is the current map of the repository's major research tracks.

For project method, start with [`README.md`](README.md) and [`docs/methodology/constraint-first-history.md`](docs/methodology/constraint-first-history.md).

For what is still missing, use [`AUDIT.md`](AUDIT.md).

## Historical foundations

### Mechanical computation

- difference engines and finite differences;
- mechanical carry propagation and radix;
- future deepening: stepped reckoners, comptometers, Curta, tolerances and wear.

Start in [`docs/mechanical/`](docs/mechanical/).

### Relay and vacuum-tube computation

- telephone-relay inheritance;
- contact bounce and imperfect switching;
- vacuum-tube speed, reliability and maintenance;
- ENIAC wiring -> coded control.

Start in [`docs/electromechanical/`](docs/electromechanical/), [`docs/electronic/`](docs/electronic/), and [`case-studies/eniac/`](case-studies/eniac/).

### Memory and storage: from physical circulation to semiconductor hierarchy

- acoustic delay lines;
- Williams tubes;
- magnetic drums;
- magnetic core;
- tape locality;
- RAMAC/direct-access disk.
- [Why LIST 4 missed five Commodore files](docs/io/why-list-4-missed-five-commodore-files.md) — a 1541 directory becomes a BASIC listing on the C64. [Experiment](experiments/1541-directory/) · [Source map](docs/references/1541-directory-source-map.md)
- [Eight queens in a floppy drive](docs/io/eight-queens-in-a-1541.md) — a 1541 counts all 92 solutions in one sector buffer. [Experiment](experiments/1541-queens/) · [Source map](docs/references/1541-queens-source-map.md)
- [When the C64 waited for its drive](docs/io/when-the-c64-waited-for-its-drive.md) — two processors divide a search and meet again on the serial bus. [Experiment](experiments/1541-team/) · [Source map](docs/references/1541-team-source-map.md)
- [How two 1541s heard one command](docs/io/how-two-1541s-heard-one-command.md) — a single upload starts two distinct drive jobs. [Experiment](experiments/1541-pair/) · [Source map](docs/references/1541-pair-source-map.md)
- [Could a C64 keep four drives busy?](docs/io/could-a-c64-keep-four-drives-busy.md) — five processors share 45 searches and return four two-byte counts. [Experiment](experiments/1541-four/) · [Source map](docs/references/1541-four-source-map.md)
- [Painting the Mandelbrot set with four 1541s](docs/io/painting-mandelbrot-with-four-1541s.md) — a C64 collects 1,600 bytes of pixels, one or five rows at a time. [Experiment](experiments/1541-mandelbrot/) · [Source map](docs/references/1541-mandelbrot-source-map.md)
- [Can a glider cross a serial cable?](docs/io/can-a-glider-cross-a-serial-cable.md) — five strips of Life share their edges. [Experiment](experiments/1541-life/) · [Source map](docs/references/1541-life-source-map.md)
- [Why floppy sector zero could mean one](docs/memory/why-floppy-sector-zero-could-mean-one.md) — CP/M skew, DOS track tables and the cost of missing a sector header. [Sector order experiment](experiments/floppy-sector-order/)
- [Why a matching floppy serial number could mean “I don't know”](docs/memory/why-a-matching-floppy-serial-meant-unknown.md) — change signals, DISKCOPY serials and dirty buffers in MS-DOS 4.00. [Media check experiment](experiments/floppy-media-check/)
- [Why storage media coexist: from punched cards to long-term archives](docs/memory/why-storage-media-coexist.md) — comparative map of removable media, bubble memory, flash, Optane, tape archives, glass/DNA research and preservation dependencies; first treatment, with device-level sources still to deepen.

- [MFlashKV (2026): accelerator-driven storage I/O](docs/memory/mflashkv-accelerator-driven-storage.md) — contemporary case; model-aware KV placement, device-side queues, overlap constraints and synthetic latency exercise; paper full text and historical lineage pending.

Start in [`docs/memory/`](docs/memory/).

### Punched media, batch and interactive computing

- cards and fixed-width records;
- physical sort/merge;
- batch economics;
- teletypes;
- CTSS;
- Multics;
- VT100 compatibility.

Start in [`docs/interaction/`](docs/interaction/) and [`case-studies/`](case-studies/).

### Sound and interaction

- [What did the Apple II bell return?](docs/interaction/what-did-the-apple-ii-bell-return.md) — a speaker switch, two ProDOS utilities and a keyboard loop that depends on the zero flag. [Experiment](experiments/apple-ii-bell/) · [Source map](docs/references/apple-ii-bell-source-map.md)

### Mainframe I/O and print recovery

- [Why a channel program needed two kinds of completion](docs/io/why-channel-programs-needed-completion-status.md) — System/360 data and command chaining, with a [late unit check trace](experiments/channel-completion-boundaries/).
- [When one page meant a whole data set](docs/io/when-one-page-meant-a-whole-data-set.md) — IBM 1403 printing, HASP spool selection and interrupted output, with a [page replay model](experiments/hasp-page-replay/) and [manual cross-checks](docs/references/hasp-printer-recovery-source-map.md).

### Displays and the portable-computer transition

- [What did a blank line save on the ZX81?](docs/interaction/what-did-a-blank-line-save-on-the-zx81.md) — a 25-byte screen, a 793-byte screen and the cost of clearing both. [Experiment](experiments/zx81-display-file/) · [Source map](docs/references/zx81-display-source-map.md)
- [Why thin-film electroluminescent displays mattered](docs/interaction/why-thin-film-electroluminescent-displays-mattered.md) — inorganic ACTFEL, GRiD Compass and DG/One, high-field reliability, power tradeoffs, and the historical EL → ALE/ALD manufacturing bridge; first treatment, with primary-source gaps explicitly recorded.

### Serial ports, telephone access and modem preservation

- [The character the IBM PC never sent](docs/io/why-the-first-pc-could-miss-a-serial-timeout.md) — VT100 and IBM PC signaling, null modems and one changed timeout mask in two 1981 BIOS revisions. [Experiment](experiments/pc-serial-timeout/) · [Source map](docs/references/pc-serial-timeout-source-map.md)
- [Why 56k modems needed a digital end — D-Modem, V.90/V.91 and PCM channel constraints](docs/interaction/why-56k-modems-needed-a-digital-end.md) — first treatment, with a modern preservation lead and an unexecuted lab plan.
- Still deepen: serial driver policies, Bell modem lineage, ISP modem-bank operations and the early packet-network substrate.

### Architecture and compatibility fossils

- word lengths;
- eight-bit byte;
- endianness;
- UNIBUS;
- low-cost 6502 economics;
- ASCII/EBCDIC/device control fossils.

- [How the IBM AT timed its own error beep](docs/architecture/how-the-at-timed-its-own-error-beep.md) — two speed tests and the refresh bit that timed the alarm. [Experiment](experiments/at-refresh-beep/) · [Source map](docs/references/at-refresh-beep-source-map.md)
- [How long did IBM wait for a floppy motor?](docs/architecture/how-long-did-ibm-wait-for-a-floppy-motor.md) — three startup rules across five ROMs and one shared shutdown timer. [Experiment](experiments/floppy-motor-wait/) · [Source map](docs/references/floppy-motor-source-map.md)
- [Why a floppy read stopped one byte over 64 KiB](docs/architecture/why-floppy-dma-stopped-at-64k.md) — IBM AT page registers, the ROM carry test and DOS retry buffers. [Boundary experiment](experiments/floppy-dma-boundary/) · [Source map](docs/references/floppy-dma-boundary-source-map.md)
- [Why the floppy driver had to keep the date](docs/architecture/why-the-floppy-driver-kept-the-date.md) — IBM PC timer wiring, BIOS rollover and MS-DOS media checks. [Midnight experiment](experiments/pc-midnight/) · [Manual and source comparison](docs/references/pc-midnight-source-map.md)
- [After commercial exit: DEC Alpha, Shenwei and the survival of architecture](docs/architecture/alpha-and-shenwei-after-commercial-exit.md) — early Alpha-related reporting, SW1600/SW26010, public software traces and the 2026 Inkbox preservation lead; instruction-level genealogy and hardware reproduction remain open.

Start in [`docs/architecture/`](docs/architecture/) and [`docs/standards/`](docs/standards/).

### Software reuse and institutional infrastructure

- Soviet GosFAP: federated catalogues, program distribution, compatibility, maintenance obligations and the economics of actual reuse;
- first-pass case study; national adoption rates and causal attribution remain open.

Start with [`case-studies/gosfap/why-a-software-fund-was-not-a-software-ecosystem.md`](case-studies/gosfap/why-a-software-fund-was-not-a-software-ecosystem.md).

### Representation, geometry, and rasterization

- exact mathematical objects versus executable geometric procedures;
- high-precision numerical validation versus formal proof;
- vector/continuous source geometry versus finite pixel sampling;
- preservation of source structure that a rendered image can erase.

Start with [`case-studies/regular-65537-gon/`](case-studies/regular-65537-gon/) and [`experiments/raster-circle-vs-65537/`](experiments/raster-circle-vs-65537/).

### Contemporary practice: scoped kernel versions

- [eBPFOS (2026): when kernel code becomes a scoped versioned resource](case-studies/contemporary-practice/2026-ebpfos-scoped-kernel-replacement.md) — pinned upstream evidence, live replacement versus verifier acceptance, ext4 runtime cohort, shared-state contracts, formal-model limitations and an unexecuted reproduction plan. Contemporary observation; not a completed historical lineage.

## Manufacturing civilization

### Semiconductor manufacturing

[`MANUFACTURING.md`](MANUFACTURING.md) is the main entrance.

It covers first-pass work on:

- silicon purity, crystal growth and wafer scaling;
- planar processing;
- mask making and lithography equipment;
- ion implantation;
- MOS manufacturability;
- yield economics;
- process control / ATE / probe / burn-in;
- fab automation, design rules, tapeout and foundry boundaries;
- facility infrastructure: UPW, clean air, gases, vacuum, thermal/vibration stability, ESD, exhaust and abatement.

The current completion status is tracked in [`MANUFACTURING-COMPLETION.md`](MANUFACTURING-COMPLETION.md).

### Materials and consumables

[`MATERIALS.md`](MATERIALS.md) covers:

- electronic-grade wet chemistry;
- photoresist and chemically amplified resist;
- CMP slurry/pads/conditioning;
- quartz, SiC and fluoropolymer process parts;
- filters and mass-flow control;
- sputter targets and CVD/ALD precursors;
- tungsten, barriers, copper plating/CMP, low-k/high-k;
- ABF and PCB material stacks;
- underfill, solder paste and TIM/lid interfaces.

### Packaging, reliability, PCB and physical interfaces

See:

- [`docs/packaging/`](docs/packaging/)
- [`docs/reliability/`](docs/reliability/)
- [`docs/pcb/`](docs/pcb/)
- [`docs/interconnect/`](docs/interconnect/)
- [`docs/thermal/`](docs/thermal/)

Coverage includes wire bonding, flip-chip, multidie packaging, hybrid bonding, moisture/popcorn cracking, electromigration, TDDB, BTI, hot carriers, whiskers, CAF/ECM, connector fretting, LGA sockets, high-speed PCB roughness/weave, via stubs, TIM aging and heat pipes.

### GPU product reliability and accountability

- [When GPU specifications became institutional promises: NVIDIA, 2008–2025](case-studies/nvidia/2008-2025-gpu-reliability-and-product-accountability.md) — selected documented incidents across package lifetime, memory/ROP configuration, power connectors, drivers, independent review access and disclosure; comparative first treatment, not a finding of common intent.

## Post-scaling and speed infrastructure

### Post-scaling integration

[`POST-SCALING.md`](POST-SCALING.md) connects:

- FinFET;
- GAA nanosheets;
- EUV and High-NA;
- HBM/TSV;
- silicon interposers;
- hybrid bonding;
- chiplets/UCIe;
- PAM4/FEC;
- retimers;
- rack power;
- cold-plate liquid cooling.

### Speed infrastructure

- [Hollow-core fibre and the speed-of-light floor](docs/interconnect/hollow-core-fibre-and-the-speed-of-light.md) — optical confinement, manufacturing constraints, measured loss versus deployment, and synthetic propagation budgets.

[`SPEED.md`](SPEED.md) follows performance pressure into:

- EUV stochastic yield;
- backside power;
- forksheet/CFET;
- HBM4;
- hybrid-bond KGD economics;
- CPO;
- 224G/448G channels;
- 800 VDC rack distribution;
- coolant chemistry;
- in-network collective offload.

## Experiments

The repository currently contains **144 runnable synthetic constraint experiments**; most are exercised across the existing CI suites.

Do not treat experiment values as historical measurements unless a specific experiment explicitly says otherwise. Their purpose is to expose mechanism and tradeoff structure.

Experiment implementations live under [`experiments/`](experiments/).

## Research maps

- [`docs/references/source-ledger.md`](docs/references/source-ledger.md) — original source ledger.
- [`docs/references/`](docs/references/) — field-set source maps and source-type caveats.
- [`ACKNOWLEDGEMENTS.md`](ACKNOWLEDGEMENTS.md) — project-wide preservation acknowledgements.
- [`docs/manufacturing/`](docs/manufacturing/) — field-set acknowledgements for manufacturing labor and infrastructure.

## Planning documents

- [`ROADMAP.md`](ROADMAP.md) — historical problem-oriented roadmap.
- [`AUDIT.md`](AUDIT.md) — current gap analysis and priority repair program.
- [`MANUFACTURING-COMPLETION.md`](MANUFACTURING-COMPLETION.md) — manufacturing/material/reliability completion map.

## The present priority

The repository is now exceptionally deep in manufacturing, but uneven across the rest of computing history.

The highest-priority missing bridges are:

1. semiconductor etch / epitaxy / anneal / metrology;
2. deeper period sourcing for SRAM cell design, FPM/EDO transitions and Flash controller history;
3. ordinary computer power supplies, VRMs and timing/clock distribution;
4. channel implementations, print-room practice, serial drivers and disk geometry;
5. the commodity-PC compatibility stack;
6. packet switching, Ethernet, TCP/IP, routing, DNS and NIC evolution.

See [`AUDIT.md`](AUDIT.md) before starting another new field set.

> **The project should now optimize for continuity: preserve the middle layers that make the spectacular endpoints understandable.**
