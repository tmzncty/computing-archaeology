# Computing archaeology research tree

Start with a question. Each branch follows a set of engineering constraints. The order suggests what to read together. Direct historical influence needs evidence in the studies themselves.

[Method](docs/methodology/constraint-first-history.md) · [Guided comparisons](README.md#reading-paths) · [Research maps](#research-maps) · [Open questions](AUDIT.md) · [Milestones](ROADMAP.md)

The tree includes **155 articles**, **9 case studies**, **144 experiments** and **34 source guides**. The method is listed separately. An experiment link opens a related runnable exercise. Check its assumptions before treating a number as evidence. A page without an experiment link may still contain a worked example or a proposed lab.

| Branch | What you can follow |
|---|---|
| [1. Computing machinery](#computing-machinery) | Carry → relays → ENIAC → word formats |
| [2. Memory and storage](#memory-and-storage) | Delay lines → core → DRAM → removable media |
| [3. People and shared systems](#people-and-shared-systems) | Cards → operators → terminals → software reuse |
| [4. Personal computers and peripherals](#personal-computers-and-peripherals) | PDP-11, the 6502, PC firmware and the 1541 |
| [5. Making chips](#making-chips) | Silicon → masks → process control → test |
| [6. Materials and facilities](#materials-and-facilities) | Cleanrooms → chemistry → thin films |
| [7. Packaging and reliability](#packaging-and-reliability) | Wire bonds → boards → failure and repair |
| [8. Scaling beyond the die](#scaling-beyond-the-die) | FinFET → HBM → networks → power and cooling |

## Computing machinery

*How do gears, switches and wires carry out an instruction?*

Source guides · [Early mechanisms](docs/references/strange-constraints-field-set.md) · [Persistent formats](docs/references/fossils-and-media-field-set.md)

### Arithmetic in motion

- [Difference engines and finite differences](docs/mechanical/why-difference-engine.md) · [Experiment](experiments/finite-differences/)
- [Pascal and the cost of a carry](docs/mechanical/why-carry-is-a-machine-problem.md) · [Experiment](experiments/carry-propagation/)

### Switching and control

- [What computing borrowed from telephone relays](docs/electromechanical/why-relays.md)
- [Contact bounce and false pulses](docs/electromechanical/why-one-switch-can-look-like-many.md) · [Experiment](experiments/relay-bounce/)
- [Tube speed and maintenance](docs/electronic/why-vacuum-tubes.md) · [Experiment](experiments/reliability-throughput/)
- Case study · [ENIAC from plugboards to coded control](case-studies/eniac/from-wiring-to-stored-program.md)
- [Front panels and bootstrap loaders](docs/interaction/why-booting-started-with-switches.md) · [Experiment](experiments/bootstrap-chain/)

### Units of representation

- [Choosing a word length](docs/architecture/why-word-lengths-were-weird.md) · [Experiment](experiments/word-packing/)
- [The eight-bit byte](docs/architecture/why-eight-bit-byte.md)
- [Byte order and compatibility](docs/architecture/why-byte-order-became-a-holy-war.md) · [Experiment](experiments/endianness/)
- Case study · [Drawing a regular 65,537-gon at finite resolution](case-studies/regular-65537-gon/from-constructibility-to-pixels.md) · [Experiment](experiments/raster-circle-vs-65537/) — Compare exact geometry with the sampled image.

[Back to the tree](#computing-archaeology-research-tree)

## Memory and storage

*When does waiting for data shape the program?*

Source guides · [Semiconductor memory](docs/references/semiconductor-memory-field-set.md)

### Where a bit waits

- [A guide to early memory technologies](docs/memory/why-early-memory-looked-weird.md)
- [Acoustic delay lines](docs/memory/why-memory-was-a-tube-of-sound.md) · [Experiment](experiments/serial-memory/)
- [Williams tubes and CRT refresh](docs/memory/why-crt-became-ram.md) · [Experiment](experiments/crt-refresh/)
- [Rotating drums and instruction placement](docs/memory/why-drum-memory-made-programmers-wait.md) · [Experiment](experiments/drum-timing/)
- [Magnetic cores and the labor of weaving](docs/memory/why-core-memory-was-worth-weaving.md) · [Experiment](experiments/core-memory/)

### Semiconductor memory

- [SRAM, DRAM and the cost of a cell](docs/memory/why-semiconductor-ram-became-a-hierarchy.md) · [Experiment](experiments/dram-array/)
- [Alpha particles from the package](docs/memory/why-alpha-particles-made-packaging-a-memory-problem.md) · [Experiment](experiments/alpha-soft-error/)
- [Error correction at memory scale](docs/memory/why-ecc-became-memory-infrastructure.md)
- [EPROM and the firmware development loop](docs/semiconductor/why-eprom-made-hardware-development-iterative.md) · [Experiment](experiments/firmware-iteration/)
- [From fixed ROM to electrically erasable memory and Flash](docs/memory/why-read-only-memory-kept-changing.md) · [Experiment](experiments/flash-erase/)
- [Stacking NAND and dies inside microSD](docs/packaging/why-microsd-became-a-stacking-laboratory.md)

### Moving media and keeping data

For motor delays, DMA and date rollover, continue to [IBM PC and AT firmware](#ibm-pc-and-at-firmware).

- [Tape and sequential access](docs/memory/why-tape-made-you-think-sequentially.md) · [Experiment](experiments/tape-locality/)
- [IBM RAMAC and direct access](docs/memory/why-disk-made-random-access-a-business-feature.md) · [Experiment](experiments/disk-locality/)
- [CP/M skew and the numbering of floppy sectors](docs/memory/why-floppy-sector-zero-could-mean-one.md) · [Experiment](experiments/floppy-sector-order/) · [Sources](docs/references/floppy-sector-order-source-map.md)
- [DOS media changes and ambiguous serial numbers](docs/memory/why-a-matching-floppy-serial-meant-unknown.md) · [Experiment](experiments/floppy-media-check/) · [Sources](docs/references/floppy-media-check-source-map.md)
- [Coexisting media and long-term archives](docs/memory/why-storage-media-coexist.md) — A survey with device-level questions still open.

[Back to the tree](#computing-archaeology-research-tree)

## People and shared systems

*Who submits the work, gets the answer and recovers a failed job?*

Source guides · [Cards, disks, buses and shared machines](docs/references/forgotten-infrastructure-field-set.md)

### Cards and batch work

- [Holes as programs and records](docs/interaction/why-programs-were-holes.md)
- [Sorting and merging physical decks](docs/interaction/why-sorting-cards-was-data-processing.md) · [Experiment](experiments/card-sort-merge/)
- [The long life of eighty columns](docs/interaction/why-eighty-columns-survived.md) · [Experiment](experiments/card-columns/)
- [Batch economics and the operator](docs/interaction/why-batch-processing-made-sense.md) · [Experiment](experiments/batch-economics/)
- [System/360 channel programs and two kinds of completion](docs/io/why-channel-programs-needed-completion-status.md) · [Experiment](experiments/channel-completion-boundaries/) · [Sources](docs/references/system360-channel-completion-source-map.md)
- [IBM 1403 and HASP print recovery](docs/io/when-one-page-meant-a-whole-data-set.md) · [Experiment](experiments/hasp-page-replay/) · [Sources](docs/references/hasp-printer-recovery-source-map.md)

### Conversation at a distance

- [Teletypes and line speed](docs/interaction/why-terminals-were-teletypes.md) · [Experiment](experiments/tty-budget/)
- [Device controls preserved in text](docs/standards/why-text-is-full-of-device-fossils.md) · [Experiment](experiments/text-fossils/)
- Case study · [CTSS and interactive time-sharing](case-studies/ctss/from-batch-to-conversation.md) · [Experiment](experiments/time-sharing/)
- Case study · [Multics and the computer utility](case-studies/multics/when-a-computer-became-a-utility.md) · [Experiment](experiments/utility-sharing/)
- [Why VT100 behavior survives](docs/interaction/why-the-vt100-still-lives-in-your-terminal.md) · [Experiment](experiments/terminal-state/)
- [The character the IBM PC never sent](docs/io/why-the-first-pc-could-miss-a-serial-timeout.md) · [Experiment](experiments/pc-serial-timeout/) · [Sources](docs/references/pc-serial-timeout-source-map.md)
- [The digital end of a 56k modem and D-Modem](docs/interaction/why-56k-modems-needed-a-digital-end.md) — The proposed preservation lab has yet to run.

### Sharing software

- Case study · [GosFAP, software catalogues and the cost of reuse](case-studies/gosfap/why-a-software-fund-was-not-a-software-ecosystem.md) — National adoption rates remain open.
- Case study · [eBPFOS and scoped kernel replacement](case-studies/contemporary-practice/2026-ebpfos-scoped-kernel-replacement.md) — Contemporary prototype. The reproduction plan remains open.

[Back to the tree](#computing-archaeology-research-tree)

## Personal computers and peripherals

*Which jobs stay on the CPU and which move into a peripheral?*

### Buses, budgets and screens

- [PDP-11 and the UNIBUS ecosystem](docs/architecture/why-unibus-made-a-small-computer-an-ecosystem.md) · [Experiment](experiments/shared-bus/)
- [Designing the 6502 backward from its price](docs/architecture/why-the-6502-was-designed-backward-from-price.md) · [Experiment](experiments/die-economics/)
- [The Apple II bell and the return value of a speaker routine](docs/interaction/what-did-the-apple-ii-bell-return.md) · [Experiment](experiments/apple-ii-bell/) · [Sources](docs/references/apple-ii-bell-source-map.md)
- [Sinclair ZX81 and the price of a blank line](docs/interaction/what-did-a-blank-line-save-on-the-zx81.md) · [Experiment](experiments/zx81-display-file/) · [Sources](docs/references/zx81-display-source-map.md)
- [Thin-film electroluminescence and portable displays](docs/interaction/why-thin-film-electroluminescent-displays-mattered.md) — A first treatment with gaps in primary evidence.
- [DEC Alpha and Shenwei after commercial exit](docs/architecture/alpha-and-shenwei-after-commercial-exit.md) — The instruction-level relationship remains open.
- Case study · [Why did a new SSD cut the graphics slot to x8?](case-studies/contemporary-practice/2024-where-the-gen5-lanes-came-from.md) — Track CPU and chipset lanes on two desktop boards.

### IBM PC and AT firmware

For the other end of a disk request, follow [sector order and media identity](#moving-media-and-keeping-data).

- [Timing the AT error beep with a refresh signal](docs/architecture/how-the-at-timed-its-own-error-beep.md) · [Experiment](experiments/at-refresh-beep/) · [Sources](docs/references/at-refresh-beep-source-map.md)
- [Five BIOS revisions and one floppy motor](docs/architecture/how-long-did-ibm-wait-for-a-floppy-motor.md) · [Experiment](experiments/floppy-motor-wait/) · [Sources](docs/references/floppy-motor-source-map.md)
- [The 64 KiB DMA boundary](docs/architecture/why-floppy-dma-stopped-at-64k.md) · [Experiment](experiments/floppy-dma-boundary/) · [Sources](docs/references/floppy-dma-boundary-source-map.md)
- [The floppy driver that had to keep the date](docs/architecture/why-the-floppy-driver-kept-the-date.md) · [Experiment](experiments/pc-midnight/) · [Sources](docs/references/pc-midnight-source-map.md)

### Commodore 1541 as a second computer

Read the first five in order. Then compare the costs of returning pixels once and exchanging cells every generation. These are new programs tested in emulation.

- [A directory in disguise and five files missing from LIST 4](docs/io/why-list-4-missed-five-commodore-files.md) · [Experiment](experiments/1541-directory/) · [Sources](docs/references/1541-directory-source-map.md)
- [Eight queens in one 1541 buffer](docs/io/eight-queens-in-a-1541.md) · [Experiment](experiments/1541-queens/) · [Sources](docs/references/1541-queens-source-map.md)
- [A C64 and a drive divide the search](docs/io/when-the-c64-waited-for-its-drive.md) · [Experiment](experiments/1541-team/) · [Sources](docs/references/1541-team-source-map.md)
- [Two drives hear one command](docs/io/how-two-1541s-heard-one-command.md) · [Experiment](experiments/1541-pair/) · [Sources](docs/references/1541-pair-source-map.md)
- [Four drives and 45 independent searches](docs/io/could-a-c64-keep-four-drives-busy.md) · [Experiment](experiments/1541-four/) · [Sources](docs/references/1541-four-source-map.md)
- [A Mandelbrot picture in four installments](docs/io/painting-mandelbrot-with-four-1541s.md) · [Experiment](experiments/1541-mandelbrot/) · [Sources](docs/references/1541-mandelbrot-source-map.md)
- [A Life glider crosses the serial cable](docs/io/can-a-glider-cross-a-serial-cable.md) · [Experiment](experiments/1541-life/) · [Sources](docs/references/1541-life-source-map.md)

[Back to the tree](#computing-archaeology-research-tree)

## Making chips

*What makes a design repeatable across a wafer?*

Source guides · [Silicon and yield](docs/references/manufacturing-substrate-field-set.md) · [Purity, masks and MOS](docs/references/manufacturing-substrate-2-field-set.md) · [Equipment, implantation and test](docs/references/manufacturing-substrate-3-field-set.md) · [Process control and inspection](docs/references/manufacturing-substrate-4-field-set.md)

### The silicon process

- [Silicon as a platform](docs/semiconductor/why-silicon-became-the-platform.md)
- [Electronic purity and background contamination](docs/semiconductor/why-semiconductor-purity-became-an-industrial-process.md) · [Experiment](experiments/dopant-signal/)
- [Planar processing and repeatable patterns](docs/semiconductor/why-planar-processing-made-ic-manufacturing-repeatable.md) · [Experiment](experiments/process-stack/)
- [The difficulty of making MOS cheaply](docs/semiconductor/why-mos-was-hard-before-it-was-cheap.md) · [Experiment](experiments/mos-margin/)
- [Ion implantation and doping control](docs/semiconductor/why-ion-implantation-made-doping-programmable.md) · [Experiment](experiments/implant-dose/)
- [Wafer diameter and output](docs/semiconductor/why-wafers-kept-getting-larger.md) · [Experiment](experiments/wafer-scale/)
- [Yield as an architectural constraint](docs/semiconductor/why-yield-is-an-architectural-constraint.md) · [Experiment](experiments/wafer-yield/)

### From drawings to exposure

- [Design rules as a manufacturing interface](docs/manufacturing/why-design-rules-became-an-interface-to-the-fab.md) · [Experiment](experiments/design-rule-interface/)
- [Tape-out and mask data preparation](docs/manufacturing/why-tapeout-became-a-data-interface-to-the-mask-shop.md) · [Experiment](experiments/layout-hierarchy/)
- [Mask replication and alignment](docs/semiconductor/why-mask-making-became-a-machine-tool-industry.md) · [Overlay experiment](experiments/lithography-overlay/) · [Defect experiment](experiments/mask-replication/)
- [The economics of lithography equipment](docs/semiconductor/why-lithography-became-a-capital-equipment-race.md) · [Experiment](experiments/lithography-throughput/)
- [EUV mirrors and vacuum](docs/lithography/why-euv-became-a-vacuum-mirror-machine.md) · [Experiment](experiments/euv-reflection-chain/)
- [High-NA exposure fields](docs/lithography/why-high-na-changed-the-exposure-machine-again.md) · [Experiment](experiments/highna-field/)
- [Stochastic defects and EUV throughput](docs/lithography/why-euv-speed-became-a-stochastic-yield-problem.md) · [Experiment](experiments/euv-stochastic-window/)

### Running and testing a fab

- [The machines around the wafer](docs/semiconductor/why-the-fab-became-a-machine-around-the-machine.md)
- [Equipment vendors and process bottlenecks](docs/manufacturing/why-equipment-vendors-became-part-of-the-process.md) · [Experiment](experiments/tool-bottleneck/)
- [The foundry boundary](docs/manufacturing/why-foundries-separated-design-from-fabrication.md) · [Experiment](experiments/foundry-boundary/)
- [Tracking wafers through a 300 mm fab](docs/manufacturing/why-the-300mm-fab-needed-a-digital-shadow.md) · [Experiment](experiments/fab-traceability/)
- [Process control and feedback](docs/manufacturing/why-process-control-became-a-product-feature.md) · [Experiment](experiments/process-control-loop/)
- [Automatic test equipment](docs/manufacturing/why-automatic-test-became-an-industry.md) · [Experiment](experiments/test-economics/)
- [Wafer probing, screening and burn-in](docs/manufacturing/why-probe-and-burn-in-screened-a-population.md) · [Experiment](experiments/screening-tradeoff/)

[Back to the tree](#computing-archaeology-research-tree)

## Materials and facilities

*What else must a factory control before a good die comes out?*

Source guides · [Fab utilities](docs/references/manufacturing-substrate-5-field-set.md) · [Consumables](docs/references/materials-and-consumables-field-set.md) · [Deposition and wiring](docs/references/deposition-and-interconnect-field-set.md) · [Interfaces and materials](docs/references/interfaces-to-home-field-set.md)

### Inside the cleanroom

- [The fab as a system of utilities](docs/facilities/why-the-fab-became-a-utility-machine.md)
- [Moving clean air](docs/facilities/why-clean-air-had-to-keep-moving.md) · [Experiment](experiments/airflow-removal/)
- [SMIF and the wafer enclosure](docs/manufacturing/why-smif-put-the-cleanroom-around-the-wafer.md) · [Experiment](experiments/minienvironment-exposure/)
- [Static charge and particles](docs/facilities/why-static-charge-became-a-yield-problem.md) · [Experiment](experiments/static-particle-attraction/)
- [Temperature stability and vibration](docs/facilities/why-temperature-and-vibration-became-process-variables.md) · [Experiment](experiments/facility-stability-budget/)
- [Ultrapure water](docs/facilities/why-ultrapure-water-became-a-process-material.md) · [Experiment](experiments/upw-contamination-budget/)
- [Specialty gases and delivery purity](docs/facilities/why-specialty-gases-became-a-fab-nervous-system.md) · [Experiment](experiments/gas-delivery-purity/)
- [Mass-flow control](docs/manufacturing/why-mass-flow-control-made-gas-recipes-repeatable.md) · [Experiment](experiments/flow-control-error/)
- [Clean vacuum and gas loads](docs/facilities/why-clean-vacuum-became-a-process-requirement.md) · [Experiment](experiments/vacuum-gas-load/)
- [Dry pumps and vacuum systems](docs/facilities/why-semiconductor-vacuum-went-dry.md) · [Experiment](experiments/vacuum-train/)
- [Exhaust and abatement](docs/facilities/why-exhaust-and-abatement-became-part-of-the-process.md) · [Experiment](experiments/abatement-capacity/)

### Keeping process materials clean

- [Electronic-grade wet chemistry](docs/materials/why-wet-chemistry-had-to-be-electronic-grade.md) · [Experiment](experiments/wet-chem-purity/)
- [Filters and contamination control](docs/materials/why-filters-became-consumable-process-parts.md) · [Experiment](experiments/filter-tradeoff/)
- [Fluoropolymers in chemical distribution](docs/materials/why-fluoropolymers-became-the-wet-chemistry-pipes.md) · [Experiment](experiments/tubing-extractables/)
- [Quartz and silicon carbide process parts](docs/materials/why-quartz-and-silicon-carbide-became-fab-furniture.md) · [Experiment](experiments/furnace-material-budget/)
- [Vacuum seals and aging](docs/materials/why-vacuum-seals-became-contamination-parts.md) · [Experiment](experiments/seal-aging-budget/)
- [Electrostatic chucks and wafer temperature](docs/manufacturing/why-electrostatic-chucks-became-thermal-process-parts.md) · [Experiment](experiments/wafer-stage-uniformity/)
- [Backside helium and thermal contact](docs/manufacturing/why-backside-helium-became-a-wafer-interface.md) · [Experiment](experiments/backside-thermal-interface/)

### Patterning, films and interconnects

- [Photoresist as a consumable](docs/materials/why-photoresist-became-a-semiconductor-consumable.md) · [Experiment](experiments/resist-window/)
- [Chemically amplified resist](docs/materials/why-chemically-amplified-resist-made-one-photon-do-more.md) · [Experiment](experiments/photoacid-amplification/)
- [Sputter targets](docs/materials/why-sputter-targets-became-consumable-thin-film-sources.md) · [Experiment](experiments/target-utilization/)
- [CVD and ALD precursors](docs/materials/why-cvd-and-ald-precursors-became-chemical-source-code.md) · [Experiment](experiments/precursor-cycle-window/)
- [Tungsten contacts and WF6](docs/materials/why-wf6-made-tungsten-a-contact-metal.md) · [Experiment](experiments/tungsten-fill/)
- [Barrier layers](docs/materials/why-barrier-layers-became-hidden-metals.md) · [Experiment](experiments/barrier-cross-section/)
- [Low-k and high-k dielectrics](docs/materials/why-dielectrics-split-into-low-k-and-high-k.md) · [Experiment](experiments/dielectric-divergence/)
- [CMP slurry and pads](docs/materials/why-cmp-created-a-slurry-and-pad-supply-chain.md) · [Experiment](experiments/cmp-planarity/)
- [Conditioning the polishing pad](docs/materials/why-cmp-pad-conditioning-became-a-process-within-the-process.md) · [Experiment](experiments/pad-conditioning-window/)
- [Copper plating and planarization](docs/materials/why-copper-needed-barrier-seed-plating-and-cmp.md) · [Experiment](experiments/copper-superfill/)

[Back to the tree](#computing-archaeology-research-tree)

## Packaging and reliability

*How does a working chip become a working machine and what fails later?*

Source guides · [Failure mechanisms](docs/references/manufacturing-completion-field-set.md)

### Connecting the die

For stack yield, hybrid bonding and the chiplet interface, continue to [multidie systems](#bringing-memory-and-compute-together).

- [Packages and the pin budget](docs/packaging/why-a-chip-needs-a-package.md) · [Experiment](experiments/package-pin-budget/)
- [Wire bonds and thermal history](docs/packaging/why-wire-bonds-failed-in-strange-colors.md) · [Experiment](experiments/bond-thermal-budget/)
- [Flip chip and shorter connections](docs/packaging/why-flip-chip-shortened-the-interconnect.md) · [Experiment](experiments/flip-chip-interconnect/)
- [Underfill and mechanical stress](docs/packaging/why-underfill-became-a-mechanical-interface.md) · [Experiment](experiments/underfill-load-sharing/)
- [ABF and substrate build-up](docs/packaging/why-abf-became-a-hidden-cpu-material.md) · [Experiment](experiments/build-up-stack/)
- [Moisture and package cracking](docs/packaging/why-moisture-made-plastic-packages-popcorn.md) · [Experiment](experiments/moisture-reflow/)
- [The lid and thermal interface](docs/packaging/why-tim-and-the-lid-became-part-of-the-processor.md) · [Experiment](experiments/thermal-interface-stack/)

### Building and inspecting boards

- [Printed wiring and assembly defects](docs/pcb/why-printed-wiring-replaced-hand-wiring.md) · [Experiment](experiments/assembly-defects/)
- [PCB routing and layers](docs/pcb/why-the-board-became-a-system-layer.md) · [Experiment](experiments/pcb-routing-density/)
- [The PCB material stack](docs/pcb/why-a-pcb-is-a-materials-stack.md) · [Experiment](experiments/pcb-material-stack/)
- [Surface mount and assembly density](docs/pcb/why-surface-mount-changed-the-board-factory.md) · [Experiment](experiments/smt-density/)
- [Printing solder paste](docs/pcb/why-solder-paste-became-a-printable-material.md) · [Experiment](experiments/solder-paste-window/)
- [Surface finishes on copper](docs/pcb/why-surface-finishes-became-electrical-and-chemical-interfaces.md) · [Experiment](experiments/surface-finish-tradeoff/)
- [Laser microvias and seed layers](docs/pcb/why-laser-microvias-needed-desmear-and-seed.md) · [Experiment](experiments/microvia-interface-prep/)
- [Electrochemical via filling](docs/pcb/why-microvia-filling-became-electrochemistry.md) · [Experiment](experiments/microvia-fill/)
- [Optical inspection and electrical test](docs/pcb/why-inspection-became-machine-vision-and-electrical-test.md) · [Experiment](experiments/inspection-tradeoff/)
- [Connector contacts and fretting](docs/interconnect/why-separable-contacts-need-plating-force-and-wipe.md) · [Experiment](experiments/contact-fretting/)
- [Precision springs in LGA sockets](docs/interconnect/why-lga-sockets-became-precision-spring-machines.md) · [Experiment](experiments/lga-contact-array/)

### Aging, failure and repair

- [Electromigration in wires](docs/reliability/why-electromigration-made-wires-a-lifetime-limit.md) · [Experiment](experiments/electromigration-stress/)
- [Dielectric breakdown over time](docs/reliability/why-tddb-made-dielectrics-have-lifetimes.md) · [Experiment](experiments/dielectric-breakdown-stress/)
- [Bias temperature instability](docs/reliability/why-bti-made-bias-a-lifetime-variable.md) · [Experiment](experiments/bti-duty-cycle/)
- [Hot carriers and switching history](docs/reliability/why-hot-carrier-aging-made-switching-history-matter.md) · [Experiment](experiments/hot-carrier-duty/)
- [Lead-free solder](docs/reliability/why-lead-free-solder-rewrote-assembly-reliability.md) · [Experiment](experiments/lead-free-fatigue/)
- [Tin whiskers](docs/reliability/why-tin-whiskers-made-metal-finishes-grow-wires.md) · [Experiment](experiments/whisker-bridge/)
- [Solder fatigue and delamination](docs/reliability/why-solder-joints-and-delamination-became-system-failures.md) · [Experiment](experiments/thermal-cycle-fatigue/)
- [Ionic residues and dendrites](docs/pcb/why-ionic-residues-can-grow-dendrites.md) · [Experiment](experiments/ecm-dendrite/)
- [Conductive anodic filaments in laminates](docs/pcb/why-caf-made-laminate-a-reliability-path.md) · [Experiment](experiments/caf-path/)
- [Aging thermal interfaces](docs/reliability/why-tim-aging-made-cooling-a-lifetime-problem.md) · [Experiment](experiments/tim-aging/)
- Case study · [NVIDIA product reliability and accountability, 2008–2025](case-studies/nvidia/2008-2025-gpu-reliability-and-product-accountability.md) — Separate incidents with different evidence for each.
- Case study · [A field note on shipping, repair and local AI](case-studies/contemporary-practice/2026-anonymized-hardware-field-note.md) — An anonymized account of one troubleshooting session.

[Back to the tree](#computing-archaeology-research-tree)

## Scaling beyond the die

*Where does the next performance limit appear?*

Source guides · [System integration](docs/references/post-scaling-field-set.md) · [Speed infrastructure](docs/references/speed-infrastructure-field-set.md)

### Transistors and power routing

- [FinFET and gate control](docs/semiconductor/why-finfet-wrapped-the-gate-around-the-channel.md) · [Experiment](experiments/finfet-gate-control/)
- [Gate-all-around nanosheets](docs/semiconductor/why-gaa-nanosheets-went-further-than-finfet.md) · [Experiment](experiments/nanosheet-width/)
- [Forksheet and CFET](docs/semiconductor/why-forksheet-and-cfet-stacked-the-transistors-too.md) · [Experiment](experiments/cfet-density/)
- [Backside power delivery](docs/power/why-backside-power-moved-the-wires-under-the-transistors.md) · [Experiment](experiments/backside-power-ir/)

### Bringing memory and compute together

Start with [ordinary semiconductor memory](#semiconductor-memory) for the cell and array constraints.

- [Multidie packaging](docs/packaging/why-advanced-packaging-became-architecture.md) · [Experiment](experiments/multidie-yield/)
- [Silicon interposers](docs/packaging/why-silicon-interposers-became-system-scale-wiring.md) · [Experiment](experiments/interposer-reach/)
- [Hybrid bonding and interconnect pitch](docs/packaging/why-hybrid-bonding-blurred-wafer-and-package.md) · [Experiment](experiments/hybrid-bond-pitch/)
- [Testing dies before bonding](docs/packaging/why-hybrid-bonding-made-known-good-die-more-valuable.md) · [Experiment](experiments/hybrid-bond-kgd/)
- [Chiplets and UCIe](docs/architecture/why-chiplets-needed-a-package-level-standard.md) · [Experiment](experiments/chiplet-partition/)
- [HBM and stacked memory](docs/memory/why-hbm-moved-memory-beside-the-processor.md) · [Experiment](experiments/hbm-bandwidth-density/)
- [The wider HBM4 interface](docs/memory/why-hbm4-made-the-memory-interface-even-wider.md) · [Experiment](experiments/hbm4-interface/)
- [MFlashKV and accelerator-driven storage](docs/memory/mflashkv-accelerator-driven-storage.md) — Contemporary study of reported results. Independent replication remains open.

### Moving bits between machines

For the physical board underneath a high-speed link, see [board construction](#building-and-inspecting-boards).

- [Copper roughness and glass weave](docs/pcb/why-copper-roughness-and-glass-weave-became-signal-integrity.md) · [Experiment](experiments/weave-roughness/)
- [Via stubs and backdrilling](docs/pcb/why-via-stubs-had-to-be-drilled-away.md) · [Experiment](experiments/via-stub-resonance/)
- [PAM4 and forward error correction](docs/interconnect/why-pam4-made-error-correction-part-of-the-link.md) · [Experiment](experiments/pam4-margin/)
- [Retimers and channel reach](docs/interconnect/why-retimers-became-active-channel-infrastructure.md) · [Experiment](experiments/retimer-budget/)
- [224G and 448G channels](docs/interconnect/why-224g-and-448g-made-the-channel-a-system.md) · [Experiment](experiments/cei-rate-budget/)
- [Co-packaged optics](docs/interconnect/why-co-packaged-optics-moved-the-laser-problem-into-the-switch.md) · [Experiment](experiments/cpo-reach/)
- [Propagation delay in hollow-core fibre](docs/interconnect/hollow-core-fibre-and-the-speed-of-light.md)
- [Collective computation inside the network](docs/networking/why-ai-networks-started-computing-the-collective.md) · [Experiment](experiments/collective-offload/)

### Power and heat at rack scale

- [Power distribution for AI racks](docs/power/why-ai-racks-made-power-delivery-a-geometry-problem.md) · [Experiment](experiments/rack-power/)
- [The move toward 800 VDC](docs/power/why-ai-racks-are-moving-toward-800vdc.md) · [Experiment](experiments/hvdc-rack-current/)
- [Heat pipes](docs/thermal/why-heat-pipes-moved-heat-without-a-pump.md) · [Experiment](experiments/heatpipe-capillary/)
- [Cold plates and liquid loops](docs/cooling/why-cold-plates-brought-plumbing-into-the-server.md) · [Experiment](experiments/coldplate-loop/)
- [Coolant chemistry and availability](docs/cooling/why-coolant-chemistry-became-compute-availability.md) · [Experiment](experiments/coolant-chemistry-window/)

[Back to the tree](#computing-archaeology-research-tree)

## Research maps

- [Source ledger](docs/references/source-ledger.md) and [source guide directory](docs/references/). Read the footnotes next to each claim for its specific evidence.
- [Manufacturing](MANUFACTURING.md), [materials](MATERIALS.md) and [the scope of completed work](MANUFACTURING-COMPLETION.md).
- [Post-scaling integration](POST-SCALING.md) and [speed infrastructure](SPEED.md).
- [Preservation and labor](ACKNOWLEDGEMENTS.md), [manufacturing overview](docs/manufacturing/README.md) and [field acknowledgements](docs/manufacturing/).

## Experiments

[Browse all experiments](experiments/) or [run the default suite](README.md#runnable-archaeology). The runner discovers one Python entry point per experiment directory. Assembly builds, emulators and external inputs have their own instructions.

## Planning documents

The [roadmap](ROADMAP.md) follows the research questions from M0 to M13. The [coverage audit](AUDIT.md) separates missing treatments from narrower topics that need deeper sources. See the [next research questions](README.md#next-research-questions) for a short list.
