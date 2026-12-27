# computing-archaeology

> **Computers are not inevitable. They are accumulated engineering decisions.**

`computing-archaeology` is an experimental history of computing: a repository for reconstructing **why computers became what they are** through material constraints, forgotten technologies, institutional choices, failed designs, labor, maintenance, standards, compatibility, and small runnable experiments.

[Research tree](INDEX.md) · [Reading paths](#reading-paths) · [Run an experiment](#runnable-archaeology) · [Open questions](AUDIT.md)

> What could engineers actually build at the time?  
> Which constraints made one design reasonable and another absurd?  
> Which physical formats became software interfaces?  
> Which successful technologies became so ordinary that their machinery and labor disappeared from memory?  
> Which old decisions survive today as compatibility, infrastructure, or manufacturing practice?

## Explore the research tree

[**Open the full tree**](INDEX.md) to find a study, its experiment and the available source guides. Each study has one home in the tree. The reading paths below cross branches to compare how different machines handled the same constraint.

| Start with a question | Follow this branch |
|---|---|
| How do gears, switches and wires carry out an instruction? | [Computing machinery](INDEX.md#computing-machinery) |
| When does waiting for data shape the program? | [Memory and storage](INDEX.md#memory-and-storage) |
| Who submits the work, gets the answer and recovers a failed job? | [People and shared systems](INDEX.md#people-and-shared-systems) |
| Which jobs stay on the CPU and which move into a peripheral? | [Personal computers and peripherals](INDEX.md#personal-computers-and-peripherals) |
| What makes a design repeatable across a wafer? | [Making chips](INDEX.md#making-chips) |
| What else must a factory control before a good die comes out? | [Materials and facilities](INDEX.md#materials-and-facilities) |
| How does a working chip become a working machine and what fails later? | [Packaging and reliability](INDEX.md#packaging-and-reliability) |
| Where does the next performance limit appear? | [Scaling beyond the die](INDEX.md#scaling-beyond-the-die) |

## Reading paths

- **Who does the work?** Start with [System/360 channels](docs/io/why-channel-programs-needed-completion-status.md). Compare a [floppy drive solving eight queens](docs/io/eight-queens-in-a-1541.md) with a [switch combining results from many machines](docs/networking/why-ai-networks-started-computing-the-collective.md). What data still have to return to the host?
- **When does parallel work pay?** Follow [the seven C64 and 1541 studies](INDEX.md#commodore-1541-as-a-second-computer), or compare [one picture](docs/io/painting-mandelbrot-with-four-1541s.md) with [64 generations of Life](docs/io/can-a-glider-cross-a-serial-cable.md). In emulation the four drives speed up one program and slow down the other.
- **Why does a disk driver care about midnight?** Follow [the PC timer](docs/architecture/why-the-floppy-driver-kept-the-date.md) into [media changes](docs/memory/why-a-matching-floppy-serial-meant-unknown.md), then look at [the DMA boundary](docs/architecture/why-floppy-dma-stopped-at-64k.md) that can interrupt a single transfer.
- **What survives a change of medium?** Follow [eighty columns](docs/interaction/why-eighty-columns-survived.md) into [terminal control characters](docs/standards/why-text-is-full-of-device-fossils.md) and [VT100 behavior](docs/interaction/why-the-vt100-still-lives-in-your-terminal.md). Look for what the next machine had to keep accepting.
- **How far must a bit travel?** Compare [rotating drums](docs/memory/why-drum-memory-made-programmers-wait.md), [DRAM arrays](docs/memory/why-semiconductor-ram-became-a-hierarchy.md), [stacked memory](docs/memory/why-hbm-moved-memory-beside-the-processor.md) and [silicon interposers](docs/packaging/why-silicon-interposers-became-system-scale-wiring.md). At each step, find the physical distance or wait that still matters.
- **What sets a processor's price?** Begin with [the 6502](docs/architecture/why-the-6502-was-designed-backward-from-price.md), then follow [wafer yield](docs/semiconductor/why-yield-is-an-architectural-constraint.md), [probe and burn-in](docs/manufacturing/why-probe-and-burn-in-screened-a-population.md) and [the cost of stacking a bad die](docs/packaging/why-hybrid-bonding-made-known-good-die-more-valuable.md).

For a deeper pass, the [manufacturing](MANUFACTURING.md) and [materials](MATERIALS.md) guides follow production. The [post-scaling](POST-SCALING.md) and [speed](SPEED.md) guides follow performance into interconnects, power and cooling. The [completion map](MANUFACTURING-COMPLETION.md) records how far the evidence goes.

## The method

Every substantial article must distinguish three layers:

1. **Historical record** — what surviving documents, machines, patents, manuals, oral histories, standards, archives and scholarship establish.
2. **Engineering reconstruction** — what follows when reasoning from period components, costs, speeds, manufacturing limits, interfaces and operational needs.
3. **Experiment** — a simulation, replica, program, paper exercise or physical demonstration that exposes one constraint.

These layers must not be silently mixed. A reconstruction needs explicit assumptions. Historical intent requires documentary evidence.

See [`docs/methodology/constraint-first-history.md`](docs/methodology/constraint-first-history.md) and [`AGENTS.md`](AGENTS.md).

## Runnable archaeology

The [experiment runner](tools/run_experiments.py) discovers one Python entry point in each [experiment directory](experiments/). To run a single example from the repository root, try [sharing a serial bus](experiments/1541-life/).

```bash
python experiments/1541-life/life.py
```

That command compares two ways to handle boundaries in Life and checks saved timings. The [VICE instructions](experiments/1541-life/README.md#reproduce-the-measurements-and-animations) explain how to take fresh measurements. Other exercises use synthetic parameters to illustrate a constraint. Check the evidence and assumptions in each study before interpreting a number.

To run the repository checks with Python 3.11, use

```bash
python -m pip install --require-hashes -r tools/requirements.txt
python tools/check_internal_links.py
python -m unittest discover -s tests
python tools/run_experiments.py
```

The internal link checker reads rendered Markdown links, including links in tables and footnotes. The index test checks that new studies, source guides and runnable examples remain discoverable.

## Six recurring patterns

### 1. The physical world leaks upward

A clean abstraction usually exists because lower layers are working hard to hide torque, rebound, propagation delay, contamination, heat, geometry, resistance, capacitance, vibration, chemical drift or statistical defects.

### 2. The medium shapes the algorithm

Cards encourage sorting and streaming; tape encourages blocking and merge workflows; drums reward timing-aware placement; disk creates seek locality; HBM and chiplets reward moving data less distance.

### 3. Compatibility outlives the original machine

80-column cards, CR/LF, byte order, VT100 behavior and old bus conventions can stop being physical constraints and become economic ones because software, data and installed systems expect them.

### 4. Computing becomes infrastructure when interfaces stabilize

A stable bus, terminal protocol, design rule, package interface or chiplet link lets work proceed independently on both sides of the boundary.

### 5. Successful technology disappears into the background

The more reliable something becomes, the less history notices it. Core weavers, ATE operators, mask-data preparation, UPW technicians, PCB process workers, connector plating, pump service and coolant maintenance are therefore part of computing history.

### 6. Speed moves the bottleneck outward

Once transistor switching improves, memory, interconnect, power, cooling, lithography statistics, package distance, rack distribution or network collectives become the next wait to eliminate.

## Next research questions

The [roadmap](ROADMAP.md) describes the research questions and milestones. The [coverage audit](AUDIT.md) separates three kinds of work.

| Kind of work | Examples |
|---|---|
| Write a first dedicated study | Selective etching, ordinary computer power supplies, clock distribution and packet networks |
| Connect existing cases | Trace the path from S-100 to PC expansion, or connect serial drivers, modems and access networks |
| Deepen the evidence | Look for period documentation of SRAM cells, FPM/EDO timing and Flash controllers |

## Source and labor policy

Source priority is documented in [`AGENTS.md`](AGENTS.md). In general:

1. primary technical documents;
2. archives and museums;
3. scholarly work;
4. institutional/oral histories;
5. technical retrospectives;
6. tertiary sources for navigation.

Corporate histories are useful but must be labeled as such. Later standards must not be projected backward as if early implementations already followed their mature wording.

The project also treats operators, assemblers, test technicians, process engineers, field service, maintenance crews, documentation teams, factory workers and preservation communities as part of the technical record.

See [`ACKNOWLEDGEMENTS.md`](ACKNOWLEDGEMENTS.md) and the field-set acknowledgements under [`docs/manufacturing/`](docs/manufacturing/).

## Related repositories

This repository explains **why a historical design made sense**. Hands-on reconstruction, interface emulation, or cross-mechanism philosophical analysis may live in companion projects instead:

- [`technical-retention`](https://github.com/tmzncty/technical-retention) — compare how states persist across mechanisms and connect exact storage engineering with philosophy and media theory;
- `mechanical-computing-playground` — build or simulate mechanisms;
- `obsolete-interface-museum` — experience obsolete interaction styles.

## License and assistance disclosure

See [`LICENSE`](LICENSE) for repository licensing.

Research framing, source triage, drafting, synthetic experiment design, navigation and repository integration include AI assistance. AI-generated historical claims are not exempt from the repository's source-verification rules.

Current AI assistance is transparently credited to **ChatGPT (GPT-5.6 Sol), OpenAI**.

> **A modern computer is not one invention. It is an enormous pile of once-visible engineering decisions that became reliable enough to disappear.**
