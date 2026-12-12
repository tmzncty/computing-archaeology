# MFlashKV (2026): when accelerator computation schedules storage I/O

> Contemporary engineering case, recorded 2026-12-07. First treatment; not a completed historical lineage. AI-assisted research: GPT-6.2 (OpenAI).

## Research question

Why might a long-context inference system move cold key/value (KV) state from scarce HBM to an SSD, and what changes when the accelerator rather than the host CPU schedules individual I/O waves?

## 1. Historical record

MiniMax's public MFlashKV repository describes an MIT-licensed accelerator-driven 4 KiB NVMe block I/O engine. Each IoLink owns one NVMe I/O queue pair. The application selects links and owns payload buffers; device-side counts, request descriptors and per-request results allow workload changes without rebuilding the graph. Submit issues the first wave; finish drains that wave and schedules remaining waves on the accelerator. Independent work can overlap storage processing.[^repo][^design]

The CUDA implementation uses GPU warp-driven DOCA GPUNetIO and RoCEv2 to an SSD host; it requires Hopper or newer and a compatible NIC. Ascend 950 AIV uses UDMA to an endpoint exported by the local CPU through URMA. The Linux target owns the NVMe controller and exports queues, slots and doorbells. This is a redistribution of I/O control, not elimination of CPUs or of the host control plane.[^repo][^design]

The target takes exclusive control of the selected controller; block writes bypass filesystem metadata and can destroy a filesystem. A dedicated offline device is required for destructive testing. The published CUDA requirements do not include Ampere (e.g. RTX 3090).[^repo]

MiniMax's M4 presentation connects MSA2 sparse attention and MFlashKV to reduced HBM capacity pressure. In the preprint, the trained indexer uses state from two layers earlier to produce the final block selections for attention. Selection and fetching have separate windows; each missed page-aligned block requires one 4 KiB read. The method is not speculative prefetch followed by a second selection. The v1 preprint was submitted on 2026-12-06 UTC; 2026-12-07 Beijing time is the reporting date, not a verified first engine-release date.[^m4][^report][^paper]

In the authors' closed-loop DeepSWE trace replay, at 768 concurrent sessions SSD-backed MFlashKV delivered 38.5K output tokens/s versus 38.8K all-HBM. Median time per output token (TPOT) was 14.2 ms in both, while p99 was 20.6 versus 20.2 ms, respectively. The SSD run still spent 1.7% of decode time waiting for reads. The replay used recorded output and matched simulated speculative acceptance, with 32 SSDs across four nodes. Table 3's 53.8K versus 38.8K compares each system's best tested throughput under a 25 ms median TPOT ceiling, not the same concurrency. These are author measurements, not live traffic or an independent replication.[^paper]

## 2. Engineering reconstruction

### Continuity and differences

Compare mechanisms, not asserted direct ancestry:

| Mechanism | Placement/control | Constraint exposed |
| --- | --- | --- |
| Virtual memory | OS maps pages, faults bring data into RAM | Capacity versus fault latency |
| Database buffer pool | Application manages pages and eviction | Workload-aware placement, writeback |
| DMA and GPU direct storage | Devices move data without host copying each payload | Transfer overhead and topology |
| MFlashKV | Accelerator issues storage request waves; model-side selection determines which KV blocks are needed | Predictability, queueing, overlap, granularity |

DMA, direct storage and MFlashKV are not interchangeable. A direct data path alone does not make attention accesses predictable. A model-aware block schedule alone does not guarantee timely I/O. The historical link between these mechanisms is a comparative research hypothesis, not proof of an intellectual lineage.

### Capacity is not latency

Let B be the number of bytes fetched in one layer, R the effective bandwidth in bytes/s, L the non-transfer overhead (including queueing), S the time for selection and W the available independent compute window. A simplified no-stall condition is S + L + B/R <= W. Residual stall is max(0, S + L + B/R - W). This is a one-window toy model, not the preprint's schedule; its separate selection and fetching windows have their own completion constraints. Dependencies, concurrency, queue saturation and shared NIC bandwidth require more detail.[^paper] A sparse model can lower B and lookahead can increase W. Neither removes SSD access latency.

For N active sessions, cold-block arrival rate and average outstanding I/O are important: Little's law relates average in-flight requests to completion rate times mean response time in a stable system. Peak advertised SSD IOPS are not the achievable IOPS under an arbitrary read/write workload, nor a guarantee of p99 latency. Block alignment reduces avoidable overfetch only insofar as data layout and selection match physical access units.

HBM remains necessary for active model state, indices, hot KV and computation. Weight offload is a distinct problem. Lower storage dollars/GB alone does not establish lower dollars per useful token: include network, SSD hosts, endurance, write amplification, capacity reserved for overprovisioning, cache misses, failures and operations. Controller ownership also changes failure isolation, observability, restoration and data-protection responsibilities.

## 3. Experiment — synthetic paper exercise, not executed on hardware

Illustrative assumptions only: S=20 microseconds, L=80 microseconds, R=4 GB/s (decimal), B=128 KiB, W=150 microseconds. Estimated total = 132.768 microseconds, nominal stall = zero. If queueing raises L to 180 microseconds, estimated total = 232.768 microseconds and residual stall = 82.768 microseconds. These are arithmetic examples, not MFlashKV measurements.

A later isolated benchmark should sweep block counts, queue depth, batch/session concurrency, hit rate and overlap window; record median/p95/p99, read/write amplification, errors, effective bandwidth, CPU usage and useful-token throughput. Compare all-HBM, CPU-scheduled storage and accelerator-scheduled storage under matched quality, workload and hardware budgets. Do not use a system disk or shared production controller.

## Evidence gaps

- The arXiv v1 full text was checked. Byte identity with the PDF added to the engine repository in revision 3abc20c is not verified.[^paper][^paper-repo]
- Need primary historical sources on mainframe channels, DMA, NVMe queues and GPUDirect Storage before asserting a continuous lineage.
- No repository build, benchmark, endurance or production reliability measurements were performed. No claim of priority or consumer GPU support.
- Companion event record: [LLM Chronicle, December 2026](https://github.com/tmzncty/LLM_Chronicle/blob/main/编年/2026/12.md).

[^repo]: MiniMax-AI, MFlashKV README and license, accessed 2026-12-07. https://github.com/MiniMax-AI/MFlashKV
[^design]: MiniMax-AI, IoLink transport design, accessed 2026-12-07. https://github.com/MiniMax-AI/MFlashKV/blob/main/DESIGN.md
[^m4]: MiniMax Research, MiniMax M4: The Intelligence Frontier Under Compute Constraints. https://www.minimax.io/blog/m4
[^report]: 科技区角, 2026-12-07, contemporary secondary reporting. https://m.x-techcon.com/article/215584.html
[^paper]: Weiqi Xu, Weiwei Chen et al., “MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving,” arXiv:2612.09588v1, submitted 2026-12-06 UTC. §§4.2, 5.1–5.4 and 8.1–8.2, Figure 13 and Table 3. https://arxiv.org/html/2612.09588v1 ; Figure 13 in the PDF: https://arxiv.org/pdf/2612.09588v1#page=22
[^paper-repo]: MiniMax-AI, engine repository commit adding the paper PDF, 2026-12-06 UTC. https://github.com/MiniMax-AI/MFlashKV/commit/3abc20c44f2dbd4fe0c73c3898cfbf174dccc403
