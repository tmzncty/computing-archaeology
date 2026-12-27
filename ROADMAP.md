# Roadmap

Each milestone starts from a historical problem. A check marks a first treatment. The open questions below it identify where the evidence, reconstruction or experiment can go further.

Use the [index](INDEX.md) to find a topic and the [coverage audit](AUDIT.md) to compare research priorities. For a path through several milestones, follow stored state from core to semiconductor memory (M5) and packaging (M13), or compare how much work a host can delegate to a channel (M7), a disk drive (M9) or a network (M13).

## M0 — Method and first excavations ✅

Goal: establish a repeatable way to separate evidence, reconstruction, and experiment.

- [x] Define the [constraint-first method](docs/methodology/constraint-first-history.md).
- [x] Establish source/citation rules and historical caution points.
- [x] Add source maps, acknowledgements, and AI-assistance disclosure.
- [x] Demonstrate the method across mechanical, electromechanical, electronic, memory, storage, interaction, architecture, and standards topics.
- [x] Attach runnable experiments with explicit model limitations.
- [x] Run experiment smoke tests and internal-link checks in CI.

The foundation now supports deeper excavations without changing the method every time.

## M1 — Mechanical computation

Questions:

- What does it cost, mechanically, to carry a digit?
- Why can addition be dramatically easier than multiplication?
- Why did decimal survive inside machines that could in principle use other radices?
- How do tolerances, backlash, inertia, and gearing alter what an algorithm looks like?

Completed first treatments:

- [x] [`docs/mechanical/why-difference-engine.md`](docs/mechanical/why-difference-engine.md) — finite differences as a way to turn tabulation into repeated addition.
- [x] [`docs/mechanical/why-carry-is-a-machine-problem.md`](docs/mechanical/why-carry-is-a-machine-problem.md) — Pascaline `sautoir`, long carry chains, complement subtraction, and radix tradeoffs.
- [x] [`experiments/finite-differences/`](experiments/finite-differences/)
- [x] [`experiments/carry-propagation/`](experiments/carry-propagation/)

Still deepen with:

- surviving Pascaline mechanism drawings/measurements;
- Leibniz stepped reckoner / stepped drum;
- Babbage Analytical Engine carry and sequencing;
- Scheutz engines;
- desk adding machines and comptometers;
- Curta;
- backlash, tolerance, wear, and a gear-train error model.

## M2 — Punched media and information machinery

Questions:

- Why did holes become a durable representation of information?
- Why were census, accounting, railway, and office workflows so important?
- How did card dimensions and column counts become software-visible constraints?
- What changes when programs are physical decks that can be dropped, sorted, duplicated, and queued?
- How do sort, match, deduplicate, and merge operations exist before general-purpose software?

Completed first treatments:

- [x] [`docs/interaction/why-programs-were-holes.md`](docs/interaction/why-programs-were-holes.md) — why punched media fit data processing.
- [x] [`docs/interaction/why-eighty-columns-survived.md`](docs/interaction/why-eighty-columns-survived.md) — IBM's 80-column card, 72/80-column programming practice, sequence fields, and format fossilization.
- [x] [`docs/interaction/why-sorting-cards-was-data-processing.md`](docs/interaction/why-sorting-cards-was-data-processing.md) — Hollerith/IBM sort pipelines, the 077 collator, sorted-stream reconciliation, and labor hidden inside “file processing.”
- [x] [`experiments/card-columns/`](experiments/card-columns/) — fixed-width card images, shuffled deck, sequence-based recovery.
- [x] [`experiments/card-sort-merge/`](experiments/card-sort-merge/) — unordered repeated lookup versus ordered merge-style comparison.

Still deepen with:

- Jacquard control media and exact transmission mechanisms;
- Hollerith's original patents and census machinery;
- primary IBM 077 operating/customer-engineering manuals;
- readers, sorters, punches, reproducing punches, tabulators;
- dedicated paper-tape history;
- verification/keypunch labor;
- multi-pass radix/card sorting experiment with realistic bin constraints.

## M3 — Relays, switching, and the telephone inheritance

Questions:

- Why did telephone switching supply useful logic components?
- What are the real costs of relay logic: speed, bounce, wear, coil power, fan-out, wiring?
- How did remote teleprinter access emerge before online computing became ordinary?

Completed first treatments:

- [x] [`docs/electromechanical/why-relays.md`](docs/electromechanical/why-relays.md)
- [x] [`docs/electromechanical/why-one-switch-can-look-like-many.md`](docs/electromechanical/why-one-switch-can-look-like-many.md)
- [x] [`experiments/relay-bounce/`](experiments/relay-bounce/)

Still deepen with:

- Stibitz/Bell Labs primary reports;
- Zuse machines;
- Harvard Mark I;
- relay adders and carry timing;
- relay logic notation, adjustment, contact materials, and maintenance;
- system-scale relay-versus-electronic timing.

## M4 — Vacuum tubes and electronic speed

Questions:

- Why accept heat, power consumption, and component failure for electronic switching?
- How much of the system problem moved into memory, power, cooling, and maintenance?
- Why was rewiring an acceptable programming method for some early machines?

Completed first treatments:

- [x] [`docs/electronic/why-vacuum-tubes.md`](docs/electronic/why-vacuum-tubes.md)
- [x] [`case-studies/eniac/from-wiring-to-stored-program.md`](case-studies/eniac/from-wiring-to-stored-program.md)
- [x] [`experiments/reliability-throughput/`](experiments/reliability-throughput/)

Still deepen with:

- Colossus primary documentation;
- ENIAC maintenance records and failure logs;
- full EDVAC correspondence/documentation;
- relay-versus-electronic system timing.

## M5 — The memory and storage problem

Early computers did not simply “have RAM” and “have a disk.” Designers searched across radically different physical phenomena.

Questions:

- Why can a mercury tube be memory?
- Why can a CRT be memory?
- Why does rotating storage force programmers to think about time and geometry?
- Why did magnetic core become such a dominant compromise?
- When does reading or simply waiting physically damage stored state?
- Why can a storage device stream quickly while still having terrible random access?
- What changes when a large business file finally supports direct record retrieval?

Completed first treatments:

- [x] [`docs/memory/why-early-memory-looked-weird.md`](docs/memory/why-early-memory-looked-weird.md) — comparative survey.
- [x] [`docs/memory/why-memory-was-a-tube-of-sound.md`](docs/memory/why-memory-was-a-tube-of-sound.md) — acoustic delay lines.
- [x] [`docs/memory/why-crt-became-ram.md`](docs/memory/why-crt-became-ram.md) — Williams–Kilburn charge storage, pickup, regeneration, density constraints, and Baby integration.
- [x] [`docs/memory/why-drum-memory-made-programmers-wait.md`](docs/memory/why-drum-memory-made-programmers-wait.md) — IBM 650 rotational timing.
- [x] [`docs/memory/why-core-memory-was-worth-weaving.md`](docs/memory/why-core-memory-was-worth-weaving.md) — coincident-current core memory, destructive read/restore, and labor.
- [x] [`docs/memory/why-tape-made-you-think-sequentially.md`](docs/memory/why-tape-made-you-think-sequentially.md) — sequential tape geometry, vacuum buffering, interblock gaps, blocking, and stream-oriented algorithms.
- [x] [`docs/memory/why-disk-made-random-access-a-business-feature.md`](docs/memory/why-disk-made-random-access-a-business-feature.md) — RAMAC direct-access motivation, moving-head geometry, manufacturing, and the new software obligations created by freedom from sequence.
- [x] [Storage media and archival dependencies](docs/memory/why-storage-media-coexist.md) — a comparison by workload.
- [x] [Floppy sector order and controller requests](docs/memory/why-floppy-sector-zero-could-mean-one.md) with a [rotation experiment](experiments/floppy-sector-order/).
- [x] [Floppy change signals and MS-DOS buffer decisions](docs/memory/why-a-matching-floppy-serial-meant-unknown.md) with a [media check experiment](experiments/floppy-media-check/).
- [x] [`experiments/serial-memory/`](experiments/serial-memory/)
- [x] [`experiments/crt-refresh/`](experiments/crt-refresh/)
- [x] [`experiments/drum-timing/`](experiments/drum-timing/)
- [x] [`experiments/core-memory/`](experiments/core-memory/)
- [x] [`experiments/tape-locality/`](experiments/tape-locality/)
- [x] [`experiments/disk-locality/`](experiments/disk-locality/) — synthetic seek/rotation/locality model.

From core, follow three questions through the [semiconductor memory sources](docs/references/semiconductor-memory-field-set.md).

- [x] How does a cell retain a bit? Compare [SRAM and DRAM](docs/memory/why-semiconductor-ram-became-a-hierarchy.md) and try the [DRAM array model](experiments/dram-array/).
- [x] Who can change a bit? Follow [EPROM development](docs/semiconductor/why-eprom-made-hardware-development-iterative.md) and [firmware iteration](experiments/firmware-iteration/) into [ROM, EEPROM and Flash](docs/memory/why-read-only-memory-kept-changing.md) and the [erase model](experiments/flash-erase/).
- [x] What happens when a bit flips? Pair [package radiation](docs/memory/why-alpha-particles-made-packaging-a-memory-problem.md) and the [soft-error model](experiments/alpha-soft-error/) with [ECC and scrubbing](docs/memory/why-ecc-became-memory-infrastructure.md).

Still deepen with:

- full Williams-tube circuit-level scanning/read/write reconstruction
- EDSAC/SEAC/CSIRAC machine-specific delay timing
- core inhibit wiring and commercial production at scale
- UNIVAC/IBM tape formats, controllers, tape marks, buffering, and operating-system libraries
- external sorting / tape merge as a full reproducible exercise
- IBM 305/350 primary manual timing and record formats
- measured floppy timing, hard-disk scheduling, bad-sector handling and CHS to LBA translation
- early SRAM cell designs and period manuals for the FPM to EDO transition
- commercial EEPROM and Flash controller histories, measured cache behavior and ECC deployment

## M6 — Stored programs, words, and instruction formats

Questions:

- Why was a word once more fundamental than a byte?
- Why did 18-, 24-, 36-, 48-, and 60-bit machines make sense?
- Why were instruction formats shaped by physical memory technology?
- Why did character processing push architectures toward different compromises?

Completed first treatments:

- [x] [`case-studies/eniac/from-wiring-to-stored-program.md`](case-studies/eniac/from-wiring-to-stored-program.md)
- [x] [`docs/architecture/why-word-lengths-were-weird.md`](docs/architecture/why-word-lengths-were-weird.md)
- [x] [`docs/architecture/why-eight-bit-byte.md`](docs/architecture/why-eight-bit-byte.md)
- [x] [`experiments/word-packing/`](experiments/word-packing/)

Still deepen with:

- Manchester Mark I and EDSAC instruction formats;
- IAS-family diffusion;
- original System/360 design papers;
- 24- and 48-bit families;
- instruction-format tradeoff explorer beyond packing.

## M7 — Batch, operators, and the missing user

Questions:

- Why was direct user interaction once economically irrational?
- What did an operator actually do?
- Why did job queues, job control, and offline peripherals exist?
- How did machine utilization shape software organization?

Completed first treatments:

- [x] [`docs/interaction/why-batch-processing-made-sense.md`](docs/interaction/why-batch-processing-made-sense.md)
- [x] [`experiments/batch-economics/`](experiments/batch-economics/)
- [x] [System/360 channel completion](docs/io/why-channel-programs-needed-completion-status.md) and [channel trace](experiments/channel-completion-boundaries/)
- [x] [HASP printer selection and output recovery](docs/io/when-one-page-meant-a-whole-data-set.md) and [page replay](experiments/hasp-page-replay/)

Still deepen with:

- original GM-NAA documentation;
- site procedures and operator accounts to compare with the HASP manuals;
- job-control languages;
- scheduler/accounting evolution;
- labor history across more installations.

## M8 — Time-sharing, terminals, and the computer utility

Questions:

- What had to become cheap or fast enough before interactive computing worked?
- Why did early terminals look like teletypes?
- How did line speed shape command languages and interfaces?
- What hardware makes mutually independent users safe enough to share one machine?
- What changes when users expect computing to be continuously available infrastructure?

Completed first treatments:

- [x] [`docs/interaction/why-terminals-were-teletypes.md`](docs/interaction/why-terminals-were-teletypes.md)
- [x] [`case-studies/ctss/from-batch-to-conversation.md`](case-studies/ctss/from-batch-to-conversation.md)
- [x] [`case-studies/multics/when-a-computer-became-a-utility.md`](case-studies/multics/when-a-computer-became-a-utility.md) — computer-utility goals, segmentation+paging, dynamic linking, protection rings, persistent shared service, and design-intent versus implementation caution.
- [x] [`docs/interaction/why-the-vt100-still-lives-in-your-terminal.md`](docs/interaction/why-the-vt100-still-lives-in-your-terminal.md) — ANSI-mode terminal state, compact display commands, 80/132-column behavior, and compatibility after the physical terminal disappears.
- [x] [Thin-film electroluminescent displays](docs/interaction/why-thin-film-electroluminescent-displays-mattered.md) — panel and power tradeoffs in portable machines.
- [x] [VT100 and IBM PC serial signaling](docs/io/why-the-first-pc-could-miss-a-serial-timeout.md) and [1981 BIOS timeout experiment](experiments/pc-serial-timeout/)
- [x] [56k modems and the digital endpoint](docs/interaction/why-56k-modems-needed-a-digital-end.md) — the preservation lab remains a proposal.
- [x] [`experiments/tty-budget/`](experiments/tty-budget/)
- [x] [`experiments/time-sharing/`](experiments/time-sharing/)
- [x] [`experiments/utility-sharing/`](experiments/utility-sharing/)
- [x] [`experiments/terminal-state/`](experiments/terminal-state/)

Still deepen with:

- full Model 33 mechanism/interface documentation
- Bell 103 and 212 lineage, ISP modem banks and measured modem behavior
- period portable service manuals, panel identification and measured power draw
- CTSS scheduler and swapping detail
- Multics implementation evolution beyond 1965 design papers
- Multics file-system/access-control details from manuals/source
- VT100 hardware, firmware, keyboard, and display-controller architecture
- `termcap` / `terminfo` and terminal capability databases
- line editors versus full-screen editors
- ANSI terminal-control standard history beyond one DEC product

## M9 — Minicomputers, buses, bootstraps, and microprocessors

Questions:

- Which constraints disappear when a computer becomes physically smaller?
- Which new constraints appear because memory and I/O remain expensive?
- Why did buses, memory maps, and peripheral ecosystems matter so much?
- How do you load software before enough software exists to understand the boot device?
- How does a target component price become an architecture constraint?

Completed first treatments:

### Loading code and connecting devices

- [x] [`docs/interaction/why-booting-started-with-switches.md`](docs/interaction/why-booting-started-with-switches.md) — PDP-8 front-panel loading, RIM/BIN loader chain, octal/operator ergonomics, and bootstrap capability amplification.
- [x] [`docs/architecture/why-unibus-made-a-small-computer-an-ecosystem.md`](docs/architecture/why-unibus-made-a-small-computer-an-ecosystem.md) — shared asynchronous bus, DMA-capable masters, memory-mapped devices, arbitration, and peripheral-platform economics.
- [x] [`docs/architecture/why-the-6502-was-designed-backward-from-price.md`](docs/architecture/why-the-6502-was-designed-backward-from-price.md) — price target -> die area -> architecture/process/yield/documentation decisions.
- [x] [`experiments/bootstrap-chain/`](experiments/bootstrap-chain/)
- [x] [`experiments/shared-bus/`](experiments/shared-bus/)
- [x] [`experiments/die-economics/`](experiments/die-economics/)

### What can a disk drive do for its host?

Start with the directory and follow the search from one drive to four. Then choose a workload. In the Mandelbrot experiment, drives return pixels. In Life, the processors exchange boundary rows every generation. The timings describe the tested emulator configurations.

- [x] [Commodore 1541 directory formatting and C64 BASIC](docs/io/why-list-4-missed-five-commodore-files.md) with a [drive and host ROM trace](experiments/1541-directory/).
- [x] [Running eight queens on the 1541](docs/io/eight-queens-in-a-1541.md) with a [6502 program and two ROM checks](experiments/1541-queens/).
- [x] [Divide work between a C64 and its 1541](docs/io/when-the-c64-waited-for-its-drive.md) and [measure the upload, overlap and wait](experiments/1541-team/).
- [x] [Compare separate and shared 1541 launches](docs/io/how-two-1541s-heard-one-command.md) with [a C64 and two emulated drives](experiments/1541-pair/).
- [x] [Measure a C64 with zero to four 1541s](docs/io/could-a-c64-keep-four-drives-busy.md) solving the [same rectangular chess problem](experiments/1541-four/).
- [x] [Render the Mandelbrot set on a C64 and four 1541s](docs/io/painting-mandelbrot-with-four-1541s.md) and [measure the cost of returning pixels](experiments/1541-mandelbrot/).
- [x] [Follow a glider across a C64 and four drives](docs/io/can-a-glider-cross-a-serial-cable.md) and [time the boundary exchanges](experiments/1541-life/).

### Displays, sound and timing on personal computers

- [x] [Sinclair ZX81 display files](docs/interaction/what-did-a-blank-line-save-on-the-zx81.md) and a [two-ROM trace of clearing and scanning](experiments/zx81-display-file/).
- [x] [Apple II speaker timing and ProDOS conventions](docs/interaction/what-did-the-apple-ii-bell-return.md) with a [6502 bus trace](experiments/apple-ii-bell/).
- [x] [IBM AT refresh timing and error beeps](docs/architecture/how-the-at-timed-its-own-error-beep.md) with a [two-ROM diagnostic trace](experiments/at-refresh-beep/).

### How a floppy request reaches the disk

Read the timing and DMA traces alongside the sector order and media checks in M5.

- [x] [IBM PC and AT floppy motor waits](docs/architecture/how-long-did-ibm-wait-for-a-floppy-motor.md) with a [five-ROM comparison](experiments/floppy-motor-wait/).
- [x] [IBM AT floppy DMA and MS-DOS recovery](docs/architecture/why-floppy-dma-stopped-at-64k.md) with a [boundary experiment and ROM trace](experiments/floppy-dma-boundary/).
- [x] [IBM PC timer channels and DOS date maintenance](docs/architecture/why-the-floppy-driver-kept-the-date.md) with a [midnight rollover experiment](experiments/pc-midnight/).

### Open questions across M9

- PDP-8 bus/peripheral ecosystem
- original PDP-11/20 UNIBUS documentation and third-party boards
- core-to-ROM bootstrap transition
- DECtape/disk boot ROMs
- Intel 4004/8008/8080
- Z80 architecture beyond the ZX81 display trace
- 6502 advertisements, data sheets, masks, production records and further participant accounts to test the price and yield reconstruction
- Altair and S-100 systems, the IBM PC bus and cross-vendor BIOS compatibility
- comparisons of peripheral register maps across machines
- physical IEC bus timing and the cost of showing fewer generations in the Life experiment

## M10 — Standards that fossilized into architecture ✅ first field set

Questions:

- Which historical accidents became compatibility requirements?
- When does installed base beat technical elegance?
- How do character encodings, byte order, buses, file formats, terminal behavior, and protocols become geology inside later systems?

Completed first treatments:

- [x] [`docs/interaction/why-eighty-columns-survived.md`](docs/interaction/why-eighty-columns-survived.md) — physical card width becoming source/file conventions.
- [x] [`docs/architecture/why-eight-bit-byte.md`](docs/architecture/why-eight-bit-byte.md) — byte width as negotiated architecture/standards outcome.
- [x] [`docs/standards/why-text-is-full-of-device-fossils.md`](docs/standards/why-text-is-full-of-device-fossils.md) — ASCII controls, CR/LF, TELNET NVT, EBCDIC, and installed-base translation.
- [x] [`docs/architecture/why-byte-order-became-a-holy-war.md`](docs/architecture/why-byte-order-became-a-holy-war.md) — PDP-11, IBM big-endian lineage, Cohen's terminology, and Internet canonical order.
- [x] [`docs/interaction/why-the-vt100-still-lives-in-your-terminal.md`](docs/interaction/why-the-vt100-still-lives-in-your-terminal.md) — a standardized physical terminal becoming a long-lived software compatibility target.
- [x] [`experiments/text-fossils/`](experiments/text-fossils/)
- [x] [`experiments/endianness/`](experiments/endianness/)
- [x] [`experiments/terminal-state/`](experiments/terminal-state/)

Still deepen with:

- original ASCII committee records and competing codes;
- original System/360 EBCDIC/design documentation;
- ANSI X3.64 development and terminal-control politics;
- `termcap`, `terminfo`, and application compatibility;
- little/big-endian rationale in more machine families;
- x86 compatibility layers;
- legacy disk sector sizes and CHS/LBA transitions;
- bus compatibility;
- serial driver conventions beyond the 1981 PC BIOS and basic VT100;
- file-format magic numbers and binary serialization fossils.

## M11 — Recurring constraints

A cross-era track should connect early computing to present systems without pretending the technologies are identical.

Themes:

- memory bandwidth and locality;
- serial versus random access;
- energy per operation;
- I/O bottlenecks;
- human waiting versus machine waiting;
- capital cost versus utilization;
- compatibility as a design constraint;
- specialized accelerators and DMA-style offload;
- remote access and centralized compute;
- buffering between mismatched timescales;
- statistical multiplexing and contention;
- physical phenomena hidden beneath stable abstractions;
- canonical serialization at system boundaries;
- background maintenance required to preserve apparently static state;
- manufacturing yield and product economics as architecture constraints;
- ecosystems forming around stable buses, protocols, and tools.

### Follow a constraint across cases

- [x] What survives a change of platform? Compare [GosFAP and software reuse](case-studies/gosfap/why-a-software-fund-was-not-a-software-ecosystem.md) with [the Alpha and Shenwei study](docs/architecture/alpha-and-shenwei-after-commercial-exit.md). The exact architectural relationship remains open.
- [x] What can a screen preserve? Read about [constructing a regular 65,537-gon](case-studies/regular-65537-gon/from-constructibility-to-pixels.md), then compare the polygon with a circle in the [pixel sampling experiment](experiments/raster-circle-vs-65537/).

For contemporary evidence, consult the [anonymized repair field note](case-studies/contemporary-practice/2026-anonymized-hardware-field-note.md), [eBPFOS prototype study](case-studies/contemporary-practice/2026-ebpfos-scoped-kernel-replacement.md) and [MFlashKV storage study](docs/memory/mflashkv-accelerator-driven-storage.md). Each records its own limits on verification and historical comparison.

## M12 — Manufacturing and reliability

How much of a machine’s cost and lifetime can we explain from its production process?

- [x] Follow the 6502 price question in M9 into [wafer yield](docs/semiconductor/why-yield-is-an-architectural-constraint.md) and the [yield model](experiments/wafer-yield/).
- [x] Trace [manufacturing](MANUFACTURING.md) and [materials](MATERIALS.md) through [assembly and reliability](MANUFACTURING-COMPLETION.md). Compare the [GPU product cases](case-studies/nvidia/2008-2025-gpu-reliability-and-product-accountability.md) for evidence available after shipment.

Open work includes etch selectivity, epitaxy, annealing, wafer preparation, process metrology and the sequence of packaging and final test.

## M13 — Bandwidth, packaging and power

Where does the cost of moving data appear when a system grows?

- [x] Continue M5 with [HBM](docs/memory/why-hbm-moved-memory-beside-the-processor.md) and [HBM4](docs/memory/why-hbm4-made-the-memory-interface-even-wider.md). Compare the [bandwidth density](experiments/hbm-bandwidth-density/) and [interface width](experiments/hbm4-interface/) models.
- [x] Follow [chiplet interfaces](docs/architecture/why-chiplets-needed-a-package-level-standard.md) and [partition costs](experiments/chiplet-partition/) into [post-scaling integration](POST-SCALING.md).
- [x] Follow [speed infrastructure](SPEED.md) from links to rack power and cooling, or compare [network collective offload](docs/networking/why-ai-networks-started-computing-the-collective.md) with the [offload model](experiments/collective-offload/).

Open work includes the history of computer power supplies and voltage regulators, clock generation and distribution, packet switching, Ethernet and network interface controllers.

## Definition of done for a substantial article

An article is ready when it includes:

1. a clearly stated historical question;
2. period constraints;
3. cited evidence near the claims it supports;
4. a distinction between documented fact and reconstruction;
5. at least one rejected alternative or tradeoff;
6. a short “what this teaches us” section;
7. references suitable for further reading;
8. ideally, an experiment or reproducible exercise;
9. source-type/caveat notes when a key source is corporate, oral, retrospective, promotional, reconstructed, or a modern descendant document;
10. explicit credit when preservation, manufacturing, operating, standards, or clerical labor materially enables the story.

## Definition of done for an experiment

A historical-engineering experiment is ready when:

1. it runs from the repository with documented commands;
2. its assumptions are explicit;
3. its default parameters are identified as historical or hypothetical;
4. its output exposes a concrete constraint;
5. its README says what the model cannot prove;
6. it is not presented as a historical emulator unless it reproduces the documented machine closely enough to justify that label;
7. CI executes its default non-interactive path.
