# APU / DSP Performance Investigations

> **Lifecycle:** [Performance - Unproven](Performance-Unproven)  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`  
> **Scope:** Source-backed investigations. No performance gain is established until Release-build route evidence and fixed-work measurements exist.

The strongest non-graphics performance questions in the reviewed fork are concentrated in the MCPX APU pipeline. The recurring pattern is not a vague “southbridge bottleneck.” It is a chain of small 32-sample audio blocks crossing worker scheduling, guest-memory translation, backend dispatch, DSP memory, DMA conversion, and a long-lived APU mutex.

This page is the entry point. Every formal item has its own technical reference. Two source findings extend existing subject pages rather than creating duplicates.

## Investigation map

| Investigation | Classification | Why it is worth measuring | Full reference |
| --- | --- | --- | --- |
| DSP JIT qualification | Existing alternate engine | Interpreter and Rust JIT already coexist; qualification may unlock a large existing optimization | [Open full page →](APU-DSP-JIT-Qualification) |
| Voice-worker dispatch and reduction | Host scheduling/aggregation | Up to 16 workers can be awakened for each nonempty 32-sample dispatch; fixed costs may dominate small worksets | [Open full page →](APU-Voice-Worker-Dispatch-and-Mix-Reduction) |
| Voice-state preparation | Prepared-state optimization | Voice fields are repeatedly loaded and decoded from guest records inside active processing | [Open full page →](Hot-Path-Audio-Prepared-Voice-Control) |
| Voice sample spans | Memory-loop restructuring | PCM/ADPCM fetches repeatedly resolve SGE/page state at very small units of work | [Open full page →](Hot-Path-Audio-Span-Based-Fetch) |
| Bulk VP → DSP mix transfer | Exact backend shortcut | The complete 32 × 32 mix matrix is sent through 1,024 generic DSP writes per subframe | [Open full page →](APU-Bulk-VP-to-DSP-Mix-Transfer) |
| DSP DMA block transfers | Memory/backend restructuring | Descriptor and DSP-side work is word-oriented and passes through an intermediate scratch buffer | [Open full page →](APU-DSP-DMA-Block-Transfers) |
| APU frame-lock contention | Measurement-first synchronization | The frame thread holds the main mutex through throttling, VP, DSP, and monitor work while vCPU MMIO writers use the same lock | [Open full page →](APU-Frame-Lock-Contention) |
| HRTF optimization | Exact/specialized signal processing | Each active HRTF voice performs a 31-tap stereo convolution with circular indexing and parameter smoothing | [Open full page →](APU-HRTF-Optimization) |
| Lazy GP/EP execution | Destructive approximation experiment | When host audio monitors VP, GP/EP may still execute even when their final audio is not heard | [Open full page →](APU-Lazy-GP-EP-Execution) |
| Peripheral opportunity counters | Instrumentation gate | OHCI, PTIMER, NVNet, IDE, and idle wakeups need runtime frequency/cost evidence before separate optimization projects | [Open full page →](Peripheral-Opportunity-Counters) |

## Source-backed priority

```mermaid
flowchart TD
    A[Existing APU frame] --> B[VP voice processing]
    B --> C[Worker wake / clear / process / reduce]
    B --> D[Voice-state and SGE/sample memory access]
    C --> E[32 x 32 VP mix matrix]
    D --> E
    E --> F[1,024 generic writes into GP X memory]
    F --> G[GP DSP interpreter or JIT]
    G --> H[DSP DMA / EP DSP / monitor]
    I[vCPU APU MMIO] --> J[APU main mutex]
    J --> A
```

The priority rule is:

```text
frequency × cost × realistically removable fraction × affected workload
```

A source loop that can theoretically execute 1.5 million backend writes per second deserves counters before a rare timer conversion. A function merely appearing “clever” does not justify a project.

## Classification rules

### Host optimization

The candidate preserves the current guest-visible result and changes host organization only. Examples:

- bulk VP-to-DSP writes with identical 24-bit conversion and layout;
- safe SGE spans that split at every required boundary;
- queryable worker-count or serial-path selection;
- mirrored HRTF history and exact SIMD kernels;
- shorter mutex ownership after immutable frame inputs are proven.

### Alternate engine qualification

The implementation already exists, but its compatibility/default status is unsettled. The DSP JIT belongs here. The first work is differential testing, not writing another JIT.

### Approximation or destructive experiment

The experiment intentionally changes timing, numerical output, or guest-observable processor execution to estimate an upper bound. Examples:

- skipping GP/EP while attempting to detect the first later observation;
- treating a mid-block guest voice record as stable without an ownership proof;
- “close enough” HRTF parameter convergence;
- immediate DSP DMA completion where the guest currently observes RUNNING for several reads.

These routes must never be described as normal optimizations until their behavioral contract is established.

### Instrumentation-only backlog

A source pattern exists, but call frequency or total cost is unknown. OHCI descriptor reads, PTIMER conversion, NVNet descriptor reuse, IDE copies, and inactive APU wakeups start here.

## Prior evidence that prevents a cold start

The reviewed code already establishes several facts:

- `dsp_init()` selects either `dsp_jit_init()` or `dsp_c_init()` from `g_config.audio.use_dsp_jit`.
- `dsp_set_engine()` synchronizes through the canonical VM state and supports runtime engine changes.
- The JIT owns X, Y, and program-memory buffers and aliases the DSP mix buffer into X memory.
- `se_frame()` creates one 32 × 32 mix matrix, runs VP, then DSP, then monitor processing while the frame thread owns the APU lock.
- Voice workers clear complete mix matrices and reduce complete matrices into a central result.
- The VP → GP handoff invokes `dsp_write_memory()` once per mixbin/sample entry.
- DSP DMA decodes descriptors, performs word-level backend accesses, and uses an explicitly marked intermediate scratch buffer.
- HRTF uses 31 taps, two channels, a circular history buffer, fractional delay interpolation, and per-sample coefficient smoothing.

Those facts should be treated as the starting model. New investigations should refine them with runtime counts rather than rediscovering the same call graph.

## Shared phase 1: opportunity counters

Counters must be low overhead, disabled by default, and owned by the thread/subsystem producing them.

```text
APU subframes
active voices by format and 2D/3D/MP class
HRTF-active voices
worker dispatches and queue lengths
workers awakened / productive / empty
worker clear, processing, wait, and reduction time
physical voice-memory reads
SGE entry reads and resolved spans
VP→DSP generic write calls and words
DSP DMA descriptors, words, backend calls, and scratch copies
GP/EP requested and executed cycles
APU mutex wait and hold time by caller/phase
idle timed wakeups and BQL activity
audio underruns and APU frame deadline misses
```

A candidate that is not reached does not receive an implementation PR.

## Shared phase 2: focused correctness comparison

Reference and candidate runs must start from independent, equivalent state. Compare:

```text
audio samples or a declared numerical/error metric
DSP registers, stack, X/Y/P memory and mix buffer
DMA descriptor/cursor/control state
interrupt and notifier sequence
voice position, envelope and loop state
snapshot result
reset, pause/resume and engine-switch behavior
```

Include negative controls that violate the optimization’s assumptions. A span test must cross a page/SGE/loop boundary. A cached voice-control test must modify a guest record during the block. A DSP bulk-write test must run a program that reads the mix-buffer alias. A lazy-DSP test must provoke a memory/status/DMA/interrupt observation.

## Shared phase 3: representative performance campaign

```text
Release build with matching symbols for attribution
A–B–B–A and B–A–A–B where state allows it
same executable where possible
same save state, input and guest-progress window
worker counts 1 / 2 / 4 / 8 / 16 / Auto
DSP interpreter and JIT
HRTF enabled and disabled
x86-64 and ARM64 where backend-specific behavior matters
```

Record whole-emulator outcomes:

- vCPU progress;
- APU frame utilization;
- CPU time per thread;
- p95/p99 frame and audio-block time;
- audio underruns;
- mutex contention;
- output divergence;
- memory use.

Local timers are explanatory evidence, not the acceptance result.

## Work deliberately not promoted

| Idea | Disposition | Reason |
| --- | --- | --- |
| Generic PCI IRQ deduplication | Remove | The generic path already exits when INTx level does not change |
| “Optimize the northbridge” | Remove | No substantial cycle-level northbridge transaction engine exists in this model |
| APU idle wakeup as a standalone project | Subtask | Measure under the lock-contention/instrumentation page first |
| OHCI descriptor batching | Instrument | Ownership and guest-RAM completion semantics are nontrivial; runtime cost unknown |
| PTIMER conversion | Instrument | Frequency and guest-PC ownership unknown; current truncation must be preserved |
| NVNet descriptor reuse | Conditional backlog | Relevant only under network traffic and needs frequency evidence |
| IDE/ATAPI direct transfer | Do not add yet | Current path already uses SG/chunk transfers; storage/block latency may dominate |

## Promotion policy

```mermaid
flowchart LR
    A[Source-backed question] --> B[Performance - Unproven]
    B --> C[Route counters + correctness comparison]
    C -->|Useful evidence, not in main| D[Performance - Researched]
    C -->|No opportunity or failed idea| E[Record result in Researched / lesson]
    D -->|Lands in main| F[Performance - Implemented]
```

A failed experiment with real evidence does not return to Unproven. It becomes Researched so the same mistake is not repeated.

## Related

- [MCPX APU & Audio](MCPX-APU-and-Audio)
- [Performance - Unproven](Performance-Unproven)
- [Performance Methodology](Performance-Methodology)
- [Debugging Lag & Hot-Path Analysis](Debugging-Lag-and-Hot-Path-Analysis)
- [Debugging Tools & Commands](Debugging-Tools-and-Commands)
