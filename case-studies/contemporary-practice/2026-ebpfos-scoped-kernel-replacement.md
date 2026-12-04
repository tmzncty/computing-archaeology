# eBPFOS (2026): when kernel code becomes a scoped versioned resource

> **Source status:** contemporary observation, 2026-12-04; upstream research prototype, not a production deployment or an independently reproduced result. The stimulus was a same-day social-media announcement; the evidence below comes from the project's own repository, frozen at commit `67d03a63ba327df58fed21e13ff672c029c02b2c`. This is a first-pass case study, not a claim of historical priority.

## Research question

Why would engineers compile an existing monolithic kernel into replaceable eBPF components instead of maintaining separate kernels, adding extension hooks, or replacing a whole machine image? What costs and safety obligations move when kernel code versions become selectable by workload but kernel data remain shared?

## 1. Contemporary record

eBPFOS describes an x86-64 research prototype based on a modified, pinned Linux 7.1.8. The compiler lowers configured kernel C functions to eBPF, groups them into components, invokes a verifier/JIT and links code into a bootable image. A publication selects a component version for a machine, process tree, cgroup, object or request; other scopes can retain earlier versions. Rollback restores code selection, not application writes or external I/O. The replacement machinery is part of the modified kernel; “no hooks” means no preselected extension hook for each replacement target, not absence of linking or dispatch infrastructure.[^readme][^design]

The authors distinguish compiling a function, executing it as eBPF, verifier acceptance, and successfully replacing/restoring it. These are different measurements, not interchangeable claims.

| Configuration | Configured C functions | Run as eBPF | Verifier accepted | Replaced/restored live |
| --- | ---: | ---: | ---: | ---: |
| minimal | 22,217 | 22,216 | 15,540 | 20,117 |
| network | 26,867 | 26,866 | 18,794 | 24,327 |
| filesystems | 30,738 | 30,737 | 20,539 | 28,132 |
| isolation | 31,692 | 31,691 | 20,980 | 29,094 |

Source: upstream README, accessed 2026-12-04.[^readme] The denominator is configured C functions, not all assembly, all Linux configurations, or every possible kernel path. For isolation, approximately 66.2% verify and 91.8% were replaced/restored. Trusted execution is not equivalent to verified execution.

### Whole-subsystem replacement: ext4

The runtime record is particularly valuable because it separates publication from workload success. Eleven retained boot records report publication and restoration of 800 function entries and 36 operation tables, with 842 loaded programs and no recorded publication/restoration errors. Only seven boots pass every workload step; four fail the same in-guest libbpf compilation step (return code 2), while loader and PostgreSQL benchmark/check steps succeed. Five additional directories lack the required compressed result file and are excluded from this cohort. The counts come from loader receipts, not an independent recount.[^ext4]

All 842 programs in the whole-ext4 runtime receipts are **trusted**, zero verified. The operation changes an ext4 implementation to another upstream-sourced ext4 implementation; it is not evidence that an ext4 volume becomes XFS without conversion. Nor does successful restoration imply reversal of intervening file writes. The README's zero-errors summary refers to publication/restoration and must not be read as eleven clean workload runs.

For comparison, the authors report one virtio-net replacement using 101 programs (21 verified, 80 trusted), and a stream of 12 updates under PostgreSQL load with 200,179 transactions and zero failures, median publication 87 ms.[^readme][^ext4] These are project-reported observations with distinct test boundaries.

### Workload specialization

The authors report throughput relative to native Linux on 4-vCPU KVM guests, with an nginx neighbour under load, for verified service fast paths: BIND DNS over TCP 14.0x; Unbound DNS over TCP 11.6x; Apache static HTTP 11.0x; Memcached GET 2.9x; Redis GET 2.5x. The README separately reports a cost ratio of 1.014x–1.142x for running linked eBPF rather than native builds across the stated workloads.[^readme][^numbers] Neither number is a general OS performance multiplier. Fast paths alter the work performed; correctness, fallback coverage, concurrency, tail latency, neighbour impact and resource use matter. The ext4 comparison itself reports HTTP +1.3%, PostgreSQL -5.8%, Redis -3.4% to -4.0%, showing workload-dependent tradeoffs.

## 2. Engineering reconstruction (not documented historical intent)

The comparison below is a conceptual map, not a sourced chronology or direct ancestry claim.

| Design family | Main unit of change | Main constraint |
| --- | --- | --- |
| Virtual machine | Guest kernel/image | Separate guest state, memory and device virtualization costs |
| Container | Workload environment over a host kernel | Shared kernel code and global objects |
| Loadable module / prepared eBPF hook | Module or designated interface | Stable extension contract; coverage of prepared interfaces |
| Kernel livepatch | Selected kernel functions | Transition consistency and compatibility with existing state |
| eBPFOS | Scoped component version | Shared objects, cross-version effects, type/link contracts, code lifetime |

If two services need contradictory implementations, a machine-wide decision forces a compromise or a second kernel. Scoped publication can reduce the blast radius and permit measured experimentation, without duplicating all kernel objects. But it shifts the difficulty from distributing whole kernels to maintaining compatible versions over shared state. A process-specific scheduler variant cannot assume that a shared run queue belongs only to that process; two filesystem implementations accessing shared inodes and caches must agree on layout, locks, ownership and invariants.

A useful abstract model is a mapping from (scope, component, operation epoch) to a version. An in-flight operation retains its selection; new operations may see a new version after a publication boundary. Retired code cannot be freed while referenced. A saved inverse can restore bindings without rewinding memory. This is a reconstruction of the design tradeoff, not a description of every implemented dispatch path.

Potential costs include compiler lowering for kernel idioms, verifier/JIT and trusted primitive assumptions, cross-component linking, lost optimization opportunities, memory occupied by retained versions, quiescence waits, and the expanding set of coexistence contracts. With multiple scopes the theoretical combinations of versions grow multiplicatively; actual reachable combinations and admissible pairwise contracts may reduce that burden. Whether maintenance becomes cheaper is an empirical question.

## 3. Formal evidence and implementation boundary

The Lean 4 model states four conditional results: one configuration per logical operation; a per-scope system view; cross-scope interaction through declared shared data; atomic switching with retained rollback. Its proof premises include well-formedness, linking, history and footprint conditions, with additional disjointness and prepared/retained inverse conditions for rollback. The model's rollback retains shared memory and ongoing logical work. It does not formalize Linux, LLVM, verifier C code, loader/JIT or hardware correctness.[^formal]

The design document explicitly labels the intended end state separately from current implementation. Its dated 2026-11-04 and 2026-11-22 notes describe safety/admission checks that remain outside the actual pipeline, including differential effects and safe-switch obligations; it also documents places where verifier behavior is wider than stock. Thus verifier acceptance under a load contract is not general functional correctness, and mathematical theorems do not establish that production executions satisfy all premises.[^design]

| Claim | Evidence classification |
| --- | --- |
| The project compiles configured Linux C and reports replacement statistics | Primary project record, not independently replicated |
| The ext4 runtime cohort restored links | Upstream experiment receipts; seven fully passing workloads, all trusted |
| Four scoped-switch claims | Conditional formal model; proofs reported by authors |
| Whole Linux is fully formally verified | Not established |
| Per-application kernel variants reduce operational cost | Engineering hypothesis |
| Arbitrary safe live swaps including incompatible state layouts | Not established |

## 4. AI and the economics of kernel maintenance

The README reports an agent changing the BPF map ID allocator in its own scope: LLVM build -40.9 s, kernel build -1.57 s, npm test +19.2 s.[^readme] The mixture of improvements and regressions is more informative than a single positive score.

A possible workflow is observation, candidate generation, compilation, admission checks, differential testing, bounded scoped deployment, measurement and rollback. AI may lower candidate-generation cost, but does not remove validation, operational supervision or shared-state consistency costs. Autonomous kernel optimization is a prospective use case, not an established safe general capability. In particular rollback of a faulty code selection cannot necessarily undo corruption or external effects.

## 5. Experiment plan (not executed here)

Use an isolated, disposable x86-64 KVM guest, pinned upstream revision and release bundle; record host, guest, LLVM version, image digest and all output. Do not test on production machines.

1. Reproduce the upstream hello example: selected cgroup sees getpgid change from 0 to 63001 and back, while a peer retains 0.
2. Repeat publication and rollback under concurrent calls, recording both selections, failures, latency and publication times; distinguish logical operation boundaries from individual calls.
3. Compare native, linked eBPF, and one verified specialized workload with equal input, concurrency and correctness checks. Record CPU, memory, throughput, p50/p99, neighbour impact and any fallback.
4. Only then attempt whole-subsystem tests with disposable data and integrity checks before/after. Preserve failed and missing-result runs, execution tiers and workload return codes.
5. Separately run the pinned Lean build; record its result and map model premises to actual enforced checks. Passing the build is not kernel validation.

This repository has not run any of these experiments or audited the proof implementation. The plan tests mechanisms, not historical intent.

## 6. Preservation and open historical questions

This snapshot preserves a contemporary attempt to move the kernel's unit of change from an image towards a scoped code version. The next historical bridge should trace earlier extensible kernels (e.g. SPIN and Exokernel), dynamic software updating, Linux livepatch, BPF verifier/JIT and workload specialization through original papers and kernel documentation. Those are comparative research leads, not claims that eBPFOS descends directly from any one project or was the first to attempt these ideas.

Open questions: coverage across hardware and configurations; independent reproducibility; shared-state compatibility and failure recovery; the operational cost of version retention and validation; which model premises are enforced; and whether application-specific optimization can remain maintainable over years.

Preservation credit belongs to the eBPFOS contributors for publishing source, design decisions, formal models and raw experiment records, including failed workload steps. This case is an observation of software engineering practice, not a new priority displacing the repository's missing historical middle layers.

[^readme]: eBPFOS contributors, README, snapshot 2026-12-04, https://github.com/eunomia-bpf/ebpfos/blob/67d03a63ba327df58fed21e13ff672c029c02b2c/README.md
[^design]: eBPFOS contributors, design document, including dated implementation caveats, https://github.com/eunomia-bpf/ebpfos/blob/67d03a63ba327df58fed21e13ff672c029c02b2c/docs/design.md
[^ext4]: eBPFOS contributors, whole-ext4 runtime record, https://github.com/eunomia-bpf/ebpfos/blob/67d03a63ba327df58fed21e13ff672c029c02b2c/experiments/final-real-applications/ext4-whole-component-runtime.md
[^formal]: eBPFOS contributors, Scoped live replacement in Lean 4, https://github.com/eunomia-bpf/ebpfos/blob/67d03a63ba327df58fed21e13ff672c029c02b2c/formal/README.md
[^numbers]: Upstream evaluation ledger (further reproduction lead linked from the README), https://github.com/eunomia-bpf/ebpfos/blob/67d03a63ba327df58fed21e13ff672c029c02b2c/docs/evaluation/paper-numbers.md
