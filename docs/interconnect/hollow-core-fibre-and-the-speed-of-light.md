# Hollow-core fibre: when interconnect engineering approaches the speed-of-light floor

Status: first treatment, 2026-12-13. Historical record, engineering reconstruction and synthetic calculation are separated below.

## Historical record: glass becomes a boundary rather than the bulk transmission medium

Kao and Hockham's 1966 paper established the case for low-loss dielectric fibre communication, with a high-index guiding region.[^kao] In ordinary silica telecom fibre, group velocity is approximately c/1.47. Glass purification cannot eliminate intrinsic Rayleigh scattering.

In 1978 Yeh, Yariv and Marom analysed cylindrical Bragg confinement of a lower-index core.[^bragg] This was a proposal, not a manufactured telecom cable. A separate microstructured route was demonstrated by Cregan et al. in 1999: a silica/air photonic crystal cladding confined light in a large air hole within selected spectral bands.[^cregan] The Bragg, photonic-bandgap and later antiresonant approaches are related engineering responses, not automatically a proven direct genealogy.

Kagomé and later tubular hollow-core designs extended guidance beyond a complete photonic bandgap. Thin glass membranes can be understood through antiresonance, while weak overlap and phase mismatch between core and cladding modes explain inhibited coupling. These are complementary descriptive tools; neither simple ray reflection nor ordinary total internal reflection from air into glass suffices.[^review]

Nested antiresonant nodeless fibres (NANF/DNANF) suppress leakage using carefully arranged thin-walled tubes. Fabrication becomes a problem of controlling geometry: stack/preform assembly, draw temperature and speed, pressure differences across hollow regions and surface tension. A successful drawing process must preserve tube-wall thickness, gaps and symmetry over length; bend-induced losses and gas contamination remain relevant. The precise historical pressure-control recipe and industrial yields require further primary documentation.

On 2025-09-01 Petrovich et al. reported 0.091 dB/km at 1550 nm, below 0.1 dB/km over 18 THz, and below 0.2 dB/km over 66 THz when non-fundamental gas absorption features are excluded.[^record] This is a research-fibre measurement, not a guaranteed installed cable specification. The same paper discusses leakage, surface scattering and microbend losses, and reports typical latency reductions near 30% relative to standard fibre. Its lower predicted future loss values are simulations, not measurements.

## Engineering reconstruction: distance becomes architecture

The causal speed limit in vacuum is exactly 299792458 m/s. Removing most of the glass interaction approaches that limit rather than removing it. A latency model for a message of B bits over a link of rate R and route length L is:

    T >= L*n_g/c + B/R + T_devices + T_queue

This simple single-link model omits protocol dependencies and assumes a message must be received in full; cut-through/overlap can change end-to-end composition. Group index n_g is not simply the phase index. A larger aggregate link bandwidth reduces serialization and congestion, but cannot reduce causal propagation time. Cache, HBM, chiplet locality, scale-up links and scale-out collectives can be viewed as different responses to this constraint; this is a systems analogy, not a historical influence claim.

## Synthetic calculation (not historical measurement)

Assume n_g=1.468 for silica, n_g=1.02 for illustrative hollow-core guidance and n_g=1 for vacuum. Propagation only, no transceivers or routing detours.

| Route length | Silica one way | Hollow core one way | Vacuum one way |
|---|---:|---:|---:|
| 1 m | 4.90 ns | 3.40 ns | 3.34 ns |
| 1 km | 4.90 µs | 3.40 µs | 3.34 µs |
| 100 km | 490 µs | 340 µs | 334 µs |
| 1000 km | 4.90 ms | 3.40 ms | 3.34 ms |

At a hypothetical 10 GHz clock, even one metre in vacuum consumes 33.36 clock periods. For a 100 km silica path converted entirely to illustrative HCF, the saving is roughly 150 µs per one-way traversal, or 300 µs per dependent round trip. Fixed propagation budgets give a route-length ratio 1.468/1.02 ≈ 1.439 and an ideal disk-area ratio ≈ 2.07. Actual geography, cable slack, routing, equipment and collective synchronization reduce the usable advantage.

Reproduce with Python (illustrative arithmetic, not a tested benchmark):

```python
c = 299_792_458
for L in (1, 1000, 100_000, 1_000_000):
    print(L, [L * n / c for n in (1.468, 1.02, 1.0)])
```

## Open work

Recover original preform/draw-process papers and industrial pressure-control evidence; quantify splice, bend, cable and lifetime yield; distinguish core group delay from whole-link latency; compare measured collective performance over metro routes rather than extrapolating from fibre loss. See companion [network archaeology](https://github.com/tmzncty/computer-network-archaeology) and [LLM Chronicle](https://github.com/tmzncty/LLM_Chronicle).

Discovery lead: Asianometry, *Hollow Core: Breakthrough Optical Fiber*, user-supplied date 2026-11-29, https://www.youtube.com/watch?v=g6mOO3D9Mkc . The supplied translated summary is not independent verification of the video or its deployment totals.

[^kao]: K. C. Kao and G. A. Hockham, 1966, https://doi.org/10.1049/piee.1966.0189 (bibliographic record).
[^bragg]: P. Yeh, A. Yariv and E. Marom, “Theory of Bragg fiber”, 1978, https://authors.library.caltech.edu/records/y7pp2-4ga62 (institutional record and abstract).
[^cregan]: R. F. Cregan et al., Science 285, 1537–1539, 1999, https://doi.org/10.1126/science.285.5433.1537 ; abstract https://pubmed.ncbi.nlm.nih.gov/10477511/ .
[^review]: “Invited commentary: hollow core glass fibre—the perfect pipe for light”, 2025, https://doi.org/10.1186/s43593-025-00086-w ; “Hollow-Core Fiber Technology: The Rising of Gas Photonics”, 2019, https://doi.org/10.3390/fib7020016 (retrospective/review).
[^record]: M. Petrovich et al., Nature Photonics 19, 1203–1208, 2025, https://doi.org/10.1038/s41566-025-01747-5 (full article; figures 2–4, conclusion, competing interests).
