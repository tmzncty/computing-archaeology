# Why thin-film electroluminescent displays mattered

**Scope:** inorganic AC thin-film electroluminescence (ACTFEL), its use in early portable computers, and the Finnish display-manufacturing route into atomic layer deposition (ALD). First treatment, 2026-12-06. Not a comprehensive history of flat panels.

## Historical question

Why could a high-voltage, usually monochrome, emissive panel be a rational choice for a portable computer in the early 1980s? Why did its manufacturing technology later find a much wider market than the panel itself?

## 1. Historical record

| Date | Evidence and boundary |
|---|---|
| 1907 | H. J. Round reported visible emission from electrically contacted silicon carbide in a short letter in *Electrical World*. This belongs to the history of semiconductor electroluminescence, not an already existing TFEL panel.[^round] |
| 1936 | Georges Destriau investigated field-induced emission in ZnS phosphors. Powder EL and semiconductor junction EL should not be conflated.[^el-history] |
| Late 1950s–1960 | Vlasenko and Popkov developed early thin-film EL structures; the 2003 review dates the practical-form report to 1960. Distinguish experiment date from publication date.[^el-history] |
| 1974 | Sharp's group reported stable, bright thin-film panels. Its double-insulator approach addressed device lifetime as well as luminance.[^sharp] |
| 1974–1977 | Suntola and Antson developed and patented a sequential compound-film growth method. US4058430A was granted on 1977-11-15, with Finnish priority in 1974.[^patent][^ald] |
| 1980 | The Finnish team publicly demonstrated its ALE-grown EL panels at SID; this was a disclosure, not yet mass production.[^ald] |
| 1982 | The GRiD Compass was marketed with a bright orange EL display. The Smithsonian account supports the year and display technology; exact panel part numbers remain to be established.[^grid] |
| 1983 | Lohja began pilot production and installed EL information boards at Helsinki-Vantaa airport. These are an independently important operational application of flat panels, not a laptop.[^ald] |
| 1984–1988 | The original Data General/One used an LCD; the 1986 Model 2 offered EL. A later historical study describes the power/portability compromise and a subsequent STN LCD configuration.[^dg] |
| 1990 | Lohja's EL operation was sold to Planar; production subsequently consolidated in Finland, according to Puurunen's retrospective.[^ald] |

The often-repeated 1985 date for both GRiD and Data General should not replace machine-specific chronology. Sharp's 1974 demonstration, a later commercial panel announcement, and a computer's market introduction are different events.

## 2. Engineering reconstruction: the panel is a high-field capacitor-like stack

A representative AC inorganic thin-film EL cross-section (not a specific historical part drawing):

```text
viewer
  glass
  transparent electrode (e.g. ITO)
  dielectric
  ZnS:Mn phosphor thin film
  dielectric
  rear electrode
```

Patterned orthogonal electrodes can address their intersections in a matrix. A sufficiently large alternating voltage across the stack produces a strong field in the phosphor; energetic electrons excite manganese luminescent centers, which emit amber/yellow light during relaxation. The emission threshold allows selected intersections to light while others receive insufficient excitation. Dielectric layers limit charge transfer and help protect against destructive breakdown; they do not make defects irrelevant.[^sharp][^physics]

For an ideal planar layer, E = V/d. In a multilayer stack, however, voltage is divided across layers according to dielectric properties, charge state and transient behavior. A phosphor field of order MV/cm is not a statement that the panel is supplied with megavolts. The high field is across a very thin material.

As an illustrative sensitivity calculation, at a fixed 75 V across an ideal 0.5 micrometre layer, E = 1.5 MV/cm. A locally 10% thinner layer would experience about 1.67 MV/cm under the same local voltage. Actual EL stacks have series dielectrics, trapped charge and defects; this is neither a measured historical field nor a breakdown prediction.

## 3. Engineering reconstruction: portability is more than mass

| Constraint | ACTFEL proposition | Early LCD proposition |
|---|---|---|
| Optical path | Emissive pixels; readable in darkness without separate backlight | Modulates ambient or supplied light; reflective implementations save backlight power |
| Viewing | Broad angle, rapid response, high contrast under suitable ambient conditions | Contrast and viewing angle could be weak in early multiplexed LCDs |
| Packaging | Flat panel, no CRT electron gun or deep evacuated envelope | Also flat |
| Electrical | High-voltage AC drive, capacitive switching and phosphor losses | Generally lower panel drive voltage and attractive battery economics |
| Color | Efficient, durable colors and especially blue were difficult; filters can discard light | Mature color LCDs also required better addressing, filters and backlighting |
| Production | Uniform phosphor/dielectric films, defect control and driver integration | Evolving glass, liquid-crystal alignment and matrix manufacturing |

This is a qualitative period-dependent comparison, not a benchmark. In a desk-to-desk portable computer, readability and compactness may outweigh battery endurance. For a battery-powered notebook, display power can dominate the tradeoff. The Data General sequence is a particularly useful case because the same family changed display approach.[^dg]

An ideal capacitive load stores U = C V²/2. A non-energy-recovering switching model has power of order C V² f, where f is the transition-cycle frequency. Real panels also have threshold behavior, dielectric and phosphor losses, multiplex duty cycle and driver recovery. High voltage alone does not determine wall-plug power: capacitance, waveform and circuit topology matter.

## 4. Manufacturing migration: TFEL to ALE to ALD

This connection has more than a retrospective similarity. The Finnish ALE program originated in the search for repeatable high-quality films for flat-panel EL devices.[^ald] Suntola and Antson's patent describes alternating exposure to complementary elemental vapors with surface-controlled growth.[^patent] Later process development expanded to compound precursors and oxide dielectrics.

Puurunen's history, written with Suntola's participation, documents the first 1974 reactor, later gas-flow reactors, the sequential deposition of the dielectric/phosphor/dielectric structure, and the eventual use of aluminum/titanium oxide nanolaminates. It also distinguishes the 1980 demonstration from 1983 pilot manufacture and 1985 expansion.[^ald] The airport installation provides a useful reported lifetime case; its 15-year service history is retrospective testimony, not independently audited maintenance logs.

```text
compact instrument display demand
    -> high-field panel reliability and uniform thin films
    -> surface-controlled cyclic film growth and reactor engineering
    -> manufacturing experience with phosphor and dielectric stacks
    -> broader materials, reactors and applications
    -> ALD in semiconductor fabrication and other industries

independent Soviet molecular-layering research (1960s)
    -> another historical origin of the ALD principle
```

The transferable assets were process control, materials chemistry, film uniformity, repeatable reactions and production-capable equipment, not the amber pixel itself. ALD is used in semiconductor processing, including high-k dielectric and conformal-film applications, but the history is neither a claim that every ALD process derives solely from Finnish EL nor a direct product lineage from EL panels to processors. In particular, Soviet molecular layering is an independent earlier origin.[^ald]

This also restores the labor behind the device: mechanical workshop fabrication, precursor handling, reactor valves and maintenance, film characterization, cleanroom construction, process qualification, high-voltage driver integration, and field servicing. The 1974–1985 history is not just a discovery followed by a product launch.

## 5. Boundaries and proposed experiment

- **Historical record:** the display reports, patent, machine dates and retrospective industrial history above.
- **Reconstruction:** the field and power models, tradeoff table and interpretation of transferable capabilities.
- **Experiment:** no executable experiment was added in this first treatment. A prospective synthetic model could sweep layer-thickness variation and switching voltage/frequency, reporting the distribution of local fields and normalized capacitive switching energy. It must not be used as a high-voltage hardware recipe or a historical failure-rate estimate.

Do not confuse inorganic ACTFEL with powder EL backlighting, LED/OLED injection electroluminescence, plasma displays or LCD. The umbrella phenomenon does not establish a direct device genealogy. EL did not disappear entirely; demanding instrument environments retained a niche.[^ald]

Open work:
- Retrieve Round's original letter, Destriau's publication and the Vlasenko–Popkov original report, rather than relying on later reviews for priority.
- Locate GRiD and DG/One period service manuals, panel part numbers, power requirements and option-specific release dates; do not infer Sharp/Planar supplier assignments for every model.
- Compare Sharp, Tektronix, Planar and Lohja patents and panel qualification data; do not assume one common process.
- Trace early color TFEL, competing LCD/plasma alternatives, and the first semiconductor production adopters of ALD using primary sources.
- Quantify actual field failure and display energy from period measurements if recoverable.

## Sources

[^round]: *Light emitting diodes – How it started*, Journal of Non-Crystalline Solids (2006), https://www.sciencedirect.com/science/article/pii/S002230930600319X — retrospective tracing the February 1907 Round letter; abstract/search excerpt consulted, original letter not yet inspected.
[^el-history]: *Electroluminescent displays: history and lessons learned* (2003), https://www.sciencedirect.com/science/article/pii/S0141938203000155 — specialist retrospective, abstract/search excerpt consulted; original early reports remain open.
[^sharp]: Chuji Suzuki, Toshio Inoguchi and Sanai Mito, *Thin Film EL Displays*, Information Display, April 1977, https://archive.informationdisplay.org/Portals/InformationDisplay/IssuePDF/V13N01-1977%20Apr.pdf#page=7 — period engineering account, indexed excerpt consulted; full scan and 1974 digest require further inspection. Corroboration: *A Review Of Display Technology Development in Japan* (1980), https://doi.org/10.1002/j.2637-496X.1980.tb01620.x.
[^physics]: *Flat-panel electronic displays: a triumph of physics, chemistry and engineering*, https://pmc.ncbi.nlm.nih.gov/articles/PMC3263809/ — technical review; indexed excerpt consulted, full text blocked at retrieval.
[^patent]: Tuomo Suntola and Jorma Antson, US4058430A, *Method for producing compound thin films*, https://patents.google.com/patent/US4058430A/en — primary patent, abstract and description; distinguishes alternating surface reactions from ordinary co-deposition.
[^ald]: Riikka L. Puurunen, *A Short History of Atomic Layer Deposition: Tuomo Suntola's Atomic Layer Epitaxy*, Chemical Vapor Deposition 20 (2014), 332–344, https://doi.org/10.1002/cvde.201402012 — full HTML consulted, especially sections on 1974 invention, 1980 disclosure and commercialization. Retrospective developed with Suntola, not contemporaneous independent testimony.
[^grid]: Smithsonian National Air and Space Museum, *A Laptop in Space*, https://airandspace.si.edu/stories/editorial/laptop-space — museum account; indexed excerpt consulted, full page unavailable through retrieval.
[^dg]: *Hardware Heritage—Briefcase-Sized Computers*, Heritage 4 (2021), https://www.mdpi.com/2571-9408/4/3/126 — full HTML consulted, Data General/One discussion and Figure 9; secondary source, period advertisements and manuals remain to be checked.

All URLs accessed or located 2026-12-06. AI-assisted research and drafting; evidence status is recorded above.
