# MFlashKV (2026): when accelerator computation schedules storage I/O

> Contemporary engineering case, recorded 2026-12-07. First treatment; not a completed historical lineage. AI-assisted research: GPT-6.2 (OpenAI).

## Research question

Why might a long-context inference system move cold key/value (KV) state from scarce HBM to an SSD, and what changes when the accelerator rather than the host CPU schedules individual I/O waves?

## 1. Historical record

MiniMax's public MFlashKV repository describes an MIT-licensed accelerator-driven 4 KiB NVMe block I/O engine. Each IoLink owns one NVMe I/O queue pair. The application selects links and owns payload buffers; device-side counts, request descriptors and per-request results allow workload changes without rebuilding the graph. Submit issues the first wave; finish drains that wave and schedules remaining waves on the accelerator. Independent work can overlap storage processing.[^repo][^design]

The CUDA implementation uses GPU warp-driven DOCA GPUNetIO and RoCEv2 to an SSD host; it requires Hopper or newer and a compatible NIC. Ascend 950 AIV uses UDMA to an endpoint exported by the local CPU through URMA. The Linux target owns the NVMe controller and exports queues, slots and doorbells. This is a redistribution of I/O control, not elimination of CPUs or of the host control plane.[^repo][^design]

The target takes exclusive control of the selected controller; block writes bypass filesystem metadata and can destroy a filesystem. A dedicated offline device is required for destructive testing. The published CUDA requirements do not include Ampere (e.g. RTX 3090).[^repo]

MiniMax's M4 presentation connects MSA2 sparse attention and MFlashKV to reduced HBM capacity pressure. Contemporary reporting describes two-layer lookahead and block-aligned selection; one report relays a vendor M4 replay with 768 sessions and 14.2 ms median output-token latency, comparable to all-HBM in that test. These are vendor claims relayed by media, not independent measurements. No general performance equivalence follows.[^m4][^report][^metrics]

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

Let B be the number of bytes fetched in one layer, R the effective bandwidth in bytes/s, L the non-transfer overhead (including queueing), S the time for selection and W the available independent compute window. A simplified no-stall condition is S + L + B/R <= W. Residual stall is max(0, S + L + B/R - W). Dependencies, overlap between selection and I/O, concurrency, queue saturation and shared NIC bandwidth require a more detailed model. A sparse model can lower B and lookahead can increase W. Neither removes SSD access latency.

For N active sessions, cold-block arrival rate and average outstanding I/O are important: Little's law relates average in-flight requests to completion rate times mean response time in a stable system. Peak advertised SSD IOPS are not the achievable IOPS under an arbitrary read/write workload, nor a guarantee of p99 latency. Block alignment reduces avoidable overfetch only insofar as data layout and selection match physical access units.

HBM remains necessary for active model state, indices, hot KV and computation. Weight offload is a distinct problem. Lower storage dollars/GB alone does not establish lower dollars per useful token: include network, SSD hosts, endurance, write amplification, capacity reserved for overprovisioning, cache misses, failures and operations. Controller ownership also changes failure isolation, observability, restoration and data-protection responsibilities.

## 3. Experiment — synthetic paper exercise, not executed on hardware

Illustrative assumptions only: S=20 microseconds, L=80 microseconds, R=4 GB/s (decimal), B=128 KiB, W=150 microseconds. Estimated total = 132.768 microseconds, nominal stall = zero. If queueing raises L to 180 microseconds, estimated total = 232.768 microseconds and residual stall = 82.768 microseconds. These are arithmetic examples, not MFlashKV measurements.

A later isolated benchmark should sweep block counts, queue depth, batch/session concurrency, hit rate and overlap window; record median/p95/p99, read/write amplification, errors, effective bandwidth, CPU usage and useful-token throughput. Compare all-HBM, CPU-scheduled storage and accelerator-scheduled storage under matched quality, workload and hardware budgets. Do not use a system disk or shared production controller.

## Evidence gaps

- The supplied fixed-revision PDF is identified but its full text could not be retrieved in this pass; no page numbers, paper authorship or detailed experimental claims are inferred.[^paper]
- Need primary historical sources on mainframe channels, DMA, NVMe queues and GPUDirect Storage before asserting a continuous lineage.
- No repository build, benchmark, endurance or production reliability measurements were performed. No claim of priority or consumer GPU support.
- Companion event record: [LLM Chronicle, December 2026](https://github.com/tmzncty/LLM_Chronicle/blob/main/编年/2026/12.md).

[^repo]: MiniMax-AI, MFlashKV README and license, accessed 2026-12-07. https://github.com/MiniMax-AI/MFlashKV
[^design]: MiniMax-AI, IoLink transport design, accessed 2026-12-07. https://github.com/MiniMax-AI/MFlashKV/blob/main/DESIGN.md
[^m4]: MiniMax Research, MiniMax M4: The Intelligence Frontier Under Compute Constraints. https://www.minimax.io/blog/m4
[^report]: 科技区角, 2026-12-07, contemporary secondary reporting. https://m.x-techcon.com/article/215584.html
[^metrics]: 區塊鏈周刊, 2026-12-07, vendor metrics relayed by secondary reporting. https://chainweeks.com/news/183862.html
[^paper]: MiniMax-AI, MFlashKV paper, revision 3abc20c (full text pending). https://github.com/MiniMax-AI/MFlashKV/blob/3abc20c/docs/MFlashKV-MiniMax.pdf
