# Why Storage Media Coexist: From Punched Cards to Long-Term Archives

Date: 2026-12-06. Comparative first treatment, not a complete device chronology.

## Research question

Why do storage technologies that appear obsolete in one workload remain viable in another? Why did direct-access disk not eliminate tape, why did flash not eliminate disk, and why are glass and DNA research competing for archival rather than ordinary online workloads?

The motivating survey is Bit by Bit Explained, [video DgjlR8K6q60](https://www.youtube.com/watch?v=DgjlR8K6q60), supplied with a chapter list and source leads by the repository maintainer. The video itself was not watched or transcribed for this article. Its chronology is a discovery map, not evidence for priority claims.

## Historical record: distinct branches rather than a replacement ladder

The US Census Bureau documents Hollerith's mechanical tabulation of the 1890 census.[^census] Cards represented selected fields through holes at predetermined positions; the system involved encoding, electrical sensing, sorting and tabulation, not merely passive storage. Neither the census population nor a reported number of cards should automatically be equated with the number of records. The later IBM 80-column format is a separate historical development.

The Computer History Museum's storage exhibits document the diversity of magnetic, optical, physical and semiconductor approaches, including technologies that did not become dominant.[^chm][^timeline] The following table is a comparative mechanism map. Dates are approximate eras of adoption or development, not unqualified invention dates.

| Branch | Representative medium/product | Physical state and access | Constraint or useful workload |
|---|---|---|---|
| Mechanical | punched card, paper tape | physical perforations; external reader | inspectability, batch movement and sorting; bulk and handling |
| Rotating magnetic | drum | magnetization on rotating cylinder | fixed heads in some implementations; wait for rotation |
| Sequential magnetic | reel and cartridge tape | magnetic tracks on flexible medium | streaming, interchange, backup, cold archival; positioning cost |
| Direct-access magnetic | HDD, IBM 350 (1956) | rotating platter and movable heads | selective record retrieval; seek, servo and head spacing |
| Removable magnetic | floppy, Zip disk | magnetic disk in exchangeable carrier | distribution, personal interchange, drive compatibility and capacity |
| Semiconductor fixed content | ROM cartridge | mask-programmed or other ROM circuitry | rapid access to distributed software; contents and hardware mapping depend on implementation |
| Magnetic solid-state | bubble memory | magnetic domains propagated along patterned paths | nonvolatile and no rotating mechanism; serial movement and cost constraints |
| Optical removable | CD, DVD, Blu-ray | optical contrast/geometry; laser sensing | reproducible distribution, interchangeable media; writable formats use different physical mechanisms |
| Semiconductor rewritable | memory card, USB drive, SSD | floating-gate or charge-trap flash and controller | low access latency, portability; retention, erase granularity, wear and firmware |
| Storage-class memory | Intel Optane / 3D XPoint | resistive-state memory; product-specific access interface | latency/endurance tier between conventional DRAM and NAND products; ecosystem and manufacturing economics |
| Archival research | glass | laser-written structures, optical readout | write-once archival density and stability; reader, writer and decoding ecosystem |
| Molecular research | synthetic DNA | nucleotide sequences; biochemical synthesis and sequencing | density and potential long retention; synthesis/read costs, latency and decoding |

The table is deliberately not a set of direct descent arrows. ROM cartridges may also include RAM or later writable media. A memory card is a form factor and interface, not necessarily one cell technology. Optical pressed, recordable and rewritable discs have distinct recording mechanisms; do not describe them all as laser-burned pits. Bubble memory is magnetic despite lacking rotating mechanical parts.

Cloud storage is a service/administrative abstraction, not another medium. Object names, replication, erasure coding, caching, network transfer and lifecycle policies sit above physical devices. Likewise, an SSD is a device/interface, not a synonym for all semiconductor storage.

Existing treatments should remain the detailed entry points:
- [Card sorting and merge](../interaction/why-sorting-cards-was-data-processing.md)
- [Drum timing](why-drum-memory-made-programmers-wait.md)
- [Tape locality](why-tape-made-you-think-sequentially.md)
- [RAMAC and direct access](why-disk-made-random-access-a-business-feature.md)
- [ROM, EEPROM and Flash](why-read-only-memory-kept-changing.md)

### RAMAC: access geometry becomes a business capability

CHM identifies the IBM 350 shipped in 1956 as a commercial hard-disk milestone: 50 large disks and a capacity equivalent to 3.75 MB when five million six-information-bit characters are counted without overhead.[^ramac] IBM character counts may include an additional check bit; neither representation should be mistaken for five million modern eight-bit bytes. The device was part of the IBM 305 RAMAC system. The existing RAMAC article contains the deeper engineering and institutional context.

### Cold archives: magnetic tape as a continuing infrastructure

CERN reported reaching one exabyte of stored experimental LHC data in December 2025, using tape as the principal long-term storage medium.[^cern] This is a documented contemporary archival deployment, not proof that all storage workloads favor tape. An installed library requires drives, robotics, cartridge tracking, scheduling, integrity checks, staff, and periodic migration even though an unmounted cartridge needs no electrical power to retain its recorded state.

### Optane: technical merit does not guarantee industrial survival

Intel's annual reporting states that it began winding down the Optane memory business in 2022.[^intel] This establishes a business decision, not a single definitive explanation for it. Reconstruction should distinguish device latency and endurance from cost, manufacturing volume, host-interface support, software adoption and alternatives. The exact material/device construction should be sourced separately rather than inferred from the marketing name.

### Glass and DNA: research demonstrations versus deployed services

Microsoft's Project Silica team published a glass-based archival write/read/decode system in Nature in 2026.[^silica] The work is a system demonstration, not evidence that glass archival services have already displaced tape at CERN. Lifetime projections depend on material, accelerated aging assumptions and future readability.

Erlich and Zielinski's 2017 DNA Fountain paper reports a density experiment equivalent to 215 PB per gram of DNA.[^dna] It is not a report of writing 215 PB of actual user data. Physical molecular density is not system-level capacity; synthesis, sequencing, redundancy, indices, storage conditions and access infrastructure also count.

## Engineering reconstruction: multiple objective functions

A storage medium can be described by a vector rather than one capacity number:

- physical state variable; encoding, addressability and read/write/erase granularity;
- time to first byte, streaming throughput and concurrent access;
- useful density after format, ECC, redundancy and spare-space overhead;
- write endurance, retention distribution, environmental requirements and failure modes;
- media, drive, controller, energy, facility and operator costs;
- manufacturing yield, replaceability, supply chain and interface stability;
- recoverability when a controller, reader, encryption key or format specification disappears.

For a sequential workload, mounting and positioning costs can be amortized over a large transfer. For scattered small requests those costs recur. For an archive with little access, powered-off media and long replacement intervals can matter more than access latency. A hybrid system can therefore use SSD for metadata and active files, HDD for online bulk capacity, and tape for cold copies. This is a conceptual arrangement, not a universal recommendation.

A minimal cost model over horizon H is:

```text
C(H) = media + reader/writer amortization + facilities + power
       + labor + integrity checking + expected repair/migration
       + retrieval and downtime costs
```

Compare equal durability and accessibility requirements, not media purchase price alone. An offline copy reduces exposure to some online attacks; it is not immunity from physical loss, faulty restores, insider compromise or expired retention.

## Preservation is a dependency chain

An archaeological analogy is useful: a surviving inscription is not necessarily a readable text. This is a modern comparative reconstruction, not a claim that ancient scribes and storage engineers had the same intent.

```text
surviving physical state
 -> readable signal with available equipment
 -> symbol/bit recovery and error correction
 -> intelligible record structure and format
 -> available cryptographic keys (if required)
 -> contextual interpretation and provenance
```

Each arrow can fail independently. A perfectly intact disk may be unreadable without its controller; recovered bytes may be meaningless without a filesystem, format description, encoding or key. A cloud service can hide all these dependencies until export or restoration is needed. Archival engineering includes maintaining documentation, reader access, checksums, verified copies and migration procedures.

The analogy to classical bibliography and textual scholarship is methodological: distinguish material survival, recoverable marks, reconstructed text and intelligible context.

## Experiment plan (not executed)

Existing [tape locality](../../experiments/tape-locality/) and [disk locality](../../experiments/disk-locality/) models already expose physical positioning costs. A future comparative experiment should reuse their concepts, not create a duplicate simulation.

Define synthetic media with mount latency M, position latency P, sustained rate B, and annualized retention cost. Compare equal datasets under a single bulk export, repeated small random retrievals, and mostly cold data with occasional restore. Compute latency as M + P + bytes/B per independent request, then vary request grouping, retention horizon, drive sharing and migration cost. Model failures separately from deterministic retrieval. The output should be a workload-dependent crossover, not a ranking of commercial products. No measurements or executed experiment are claimed here.

## Open research queue

- Punched-paper media: census original reports and patents; distinguish Jacquard control, Hollerith data representation, IBM formats and paper tape.
- Floppy and Zip. The [floppy media check study](why-a-matching-floppy-serial-meant-unknown.md) covers removal and cache decisions. The [sector order study](why-floppy-sector-zero-could-mean-one.md) follows CP/M translation and DOS track reads. Measured drive timing, error recovery and Zip mechanisms remain open.
- ROM cartridge: specific bus maps, mapper circuitry, manufacture and software distribution; separate fixed ROM from writable cartridge variants.
- Bubble memory: Bell Labs papers, field-generation and domain propagation, commercial Intel and other device manuals, deployment records, and reasons for withdrawal.
- CD/DVD/Blu-ray: format books or available standards; pressed versus recordable versus rewritable media, optical geometry, ECC and compatibility.
- Flash storage: first commercial implementations, removable-card standards, USB mass storage, ATA/NVMe interfaces and FTL/power-loss recovery.
- Optane: device and platform manuals, storage versus persistent-memory modes, benchmark methodology, and economic evidence; no unsupported causal claim.
- Tape archive: CERN library operational publications, LTO generation standards, media migration, checksum and restore practices.
- Glass/DNA: follow peer-reviewed density, longevity, access latency, end-to-end costs and reader dependencies rather than vendor lifetime headlines.

These are source-deepening targets, not claims that the individual histories are complete.

## References

[^census]: US Census Bureau, “January 2016: Herman Hollerith and Mechanical Tabulation,” institutional historical retrospective, https://www.census.gov/about/history/stories/monthly/2016/january-2016.html
[^chm]: Computer History Museum, *The Storage Engine*, curated exhibit, https://www.computerhistory.org/storageengine/timeline/
[^timeline]: Computer History Museum, “Memory & Storage,” *Timeline of Computer History*, https://www.computerhistory.org/timeline/memory-storage/
[^ramac]: Computer History Museum, “1956: First commercial hard disk drive shipped,” https://www.computerhistory.org/storageengine/first-commercial-hard-disk-drive-shipped/
[^cern]: CERN, “CERN hits one exabyte of stored experimental data from the LHC,” institutional operational announcement, December 2025, https://home.web.cern.ch/cern-hits-one-exabyte-stored-experimental-data-lhc
[^intel]: Intel, 2023 Form 10-K, reporting the 2022 Optane wind-down, https://www.intc.com/filings-reports/all-sec-filings/content/0000050863-24-000010/intc-20231230.htm
[^silica]: Microsoft Research Project Silica Team, “Laser writing in glass for dense, fast and efficient archival data storage,” *Nature* 650, 606–612 (2026), https://doi.org/10.1038/s41586-025-10042-w
[^dna]: Yaniv Erlich and Dina Zielinski, “DNA Fountain enables a robust and efficient storage architecture,” *Science* 355, 950–954 (2017), https://pubmed.ncbi.nlm.nih.gov/28254941/
