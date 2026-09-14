# Vulkan Vertex Uploads & Render-Pass Lifetime

xemu keeps a Vulkan-side vertex-RAM mirror so guest vertex data can be consumed efficiently by Vulkan draws. Keeping that mirror coherent sounds simple until a guest write occurs while a command buffer already contains draws that may have consumed the old contents.

The important optimization question is therefore not “can this copy become `memcpy`?” It is:

> **Can the renderer prove that no earlier draw in the active command buffer has already consumed the page being overwritten?**

If the answer is yes, a direct mapped host write can avoid an ordered Vulkan copy and the render-pass disruption associated with that copy. If the answer is no, xemu must keep the ordered staged path.

The active implementation/research reference is [PR #87](https://github.com/Mainkill1/xemu/pull/87).

## Why vertex uploads affect render-pass lifetime

Guest-visible VRAM can change between draws. When a dirty vertex range must be reflected into the Vulkan vertex buffer, the conservative path records synchronization and a copy:

```text
previous vertex reads
    ↓
vertex-read → transfer-write barrier
    ↓
staging data
    ↓
vkCmdCopyBuffer
    ↓
transfer-write → vertex-read barrier
    ↓
later vertex reads
```

The ordering is correct, but the renderer may need to leave draw/render-pass recording to issue nondraw commands. Repeating this frequently creates command-buffer and render-pass churn.

Morrowind exposes this pattern heavily because it can update vertex data many times per guest display-write interval.

## The safety invariant

A direct write into the persistently mapped vertex mirror is safe during an active batch only when the overwritten page has **not** been consumed by an earlier draw recorded in that same command buffer.

The distinction is temporal:

```text
CPU write occurs BEFORE any recorded draw reads page
    → direct mapped write may be safe

CPU write occurs AFTER an earlier recorded draw reads page
    → old draw still depends on old contents
    → direct write would destroy ordering
    → ordered staged copy is required
```

This is why “replace staging copies with memcpy” is an incorrect description of the optimization.

## High-level flow

```mermaid
flowchart TD
    A[Guest vertex RAM becomes dirty] --> B[Determine dirty page range]
    B --> C{Command buffer active?}
    C -->|No| D[Direct mapped write]
    C -->|Yes| E{Read tracking active?}
    E -->|No| F[Conservative staged copy]
    E -->|Yes| G{Any page already read by earlier draw?}
    G -->|No| H[Direct mapped write]
    G -->|Yes| F
    F --> I[Vertex-read → transfer-write barrier]
    I --> J[Append staging data]
    J --> K[vkCmdCopyBuffer]
    K --> L[Transfer-write → vertex-read barrier]
    D --> M[Later draw sees new contents]
    H --> M
    L --> M
```

## Important source files

| File | Responsibility |
| --- | --- |
| `hw/xbox/nv2a/pgraph/vk/draw.c` | Collects vertex ranges, marks pages consumed by actually recorded draws, decides whether an active-batch dirty range is fresh |
| `hw/xbox/nv2a/pgraph/vk/vertex.c` | Updates the Vulkan vertex-RAM mirror; direct-write versus staged-copy implementation and barriers |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | Read-page tracking state, pending ranges, batch-lifetime flags |
| `hw/xbox/nv2a/pgraph/vk/renderer.c` | Command-buffer/batch lifecycle and reset boundaries |
| `hw/xbox/nv2a/pgraph/vk/buffer.c` | Buffer allocation/growth/staging mechanics |
| `hw/xbox/nv2a/pgraph/vk/perf.c` | Diagnostic counters and timing used to classify direct/staged copy behavior |

## Tracking state

The PR maintains state conceptually equivalent to:

```text
pending_vertex_ram_reads[]
num_pending_vertex_ram_reads

vertex_ram_read_pages
num_vertex_ram_read_pages

vertex_ram_read_tracking_active
vertex_ram_updated_in_batch
vertex_ram_read_tracking_idle_batches
```

`vertex_ram_read_pages` is intentionally conservative: a byte-per-page footprint records whether any earlier draw in the current tracked batch consumed that page.

The design prefers a false positive that forces the safe staged path over a false negative that corrupts ordering.

## From draw preparation to page ownership

The renderer cannot mark pages too early. Draw preparation itself can finish/submit the previous command buffer, so page ownership must correspond to the draw that is actually recorded in the current buffer.

The flow is:

```text
collect vertex ranges required by candidate draw
    ↓
pending_vertex_ram_reads[]
    ↓
prepare resources / pipeline / command buffer
    ↓
record draw in the current batch
    ↓
mark pending ranges as consumed in vertex_ram_read_pages[]
    ↓
clear pending list
```

The current code explicitly marks pending pages only after preparation, so a batch rollover during preparation cannot poison the footprint of the new command buffer with reads that belonged to the old one.

## Dirty-range decision

When guest vertex RAM is synchronized, `draw.c` checks the page footprint.

Conceptually:

```c
can_write_directly = vertex_ram_read_tracking_active;

for each page in dirty range:
    if page was read by earlier draw in active batch:
        can_write_directly = false;
        break;

pgraph_vk_update_vertex_ram_buffer(..., can_write_directly);
```

If tracking is inactive, the renderer deliberately chooses the conservative answer for an active command buffer.

This prevents a quiet workload from paying permanent per-draw bookkeeping merely to make an optimization that it rarely uses possible.

## `pgraph_vk_update_vertex_ram_buffer()`

The important implementation boundary lives in `vertex.c`.

The current function accepts both the ordinary update information and an `allow_mapped_write` decision supplied by the draw-side lifetime proof.

The behavior is:

```text
if no command buffer is active
    → direct mapped write

else if draw.c proved the active-batch range unread
    → direct mapped write

else
    → ordered staging copy
```

The direct path is a host `memcpy()` into the mapped Vulkan-side vertex mirror. During an active command buffer, it is only taken after the page-lifetime proof described above.

## The staged path and why the barriers remain

For a page that has already been consumed in the active command buffer, the renderer preserves an ordered GPU-visible update.

Before the copy:

```text
srcAccess = VK_ACCESS_VERTEX_ATTRIBUTE_READ_BIT
dstAccess = VK_ACCESS_TRANSFER_WRITE_BIT

srcStage  = VK_PIPELINE_STAGE_VERTEX_INPUT_BIT
dstStage  = VK_PIPELINE_STAGE_TRANSFER_BIT
```

Then:

```text
vkCmdCopyBuffer(staging → vertex mirror)
```

After the copy:

```text
srcAccess = VK_ACCESS_TRANSFER_WRITE_BIT
dstAccess = VK_ACCESS_VERTEX_ATTRIBUTE_READ_BIT

srcStage  = VK_PIPELINE_STAGE_TRANSFER_BIT
dstStage  = VK_PIPELINE_STAGE_VERTEX_INPUT_BIT
```

The first barrier preserves earlier reads before the overwrite. The second exposes the transferred data to future vertex-input reads.

Removing these barriers from the already-consumed-page path would destroy the very ordering that makes the fallback correct.

## Staging-buffer exhaustion

A second lifetime issue exists when the staging allocation does not have enough space.

The current path can finish the batch before reusing or replacing staging storage because commands in the active submission may still reference that allocation. After the finish, direct host update becomes safe because the prior command buffer has completed its dependency boundary.

This is another example of the same principle: memory reuse cannot be reasoned about independently of command-buffer lifetime.

## Batch lifetime

```mermaid
sequenceDiagram
    participant CPU as Guest / CPU VRAM
    participant R as Vulkan renderer
    participant GPU as Active command buffer

    R->>R: Collect vertex ranges for draw
    R->>GPU: Record draw
    R->>R: Mark consumed pages

    CPU->>R: Dirty vertex page

    alt Page not consumed by earlier recorded draw
        R->>R: Direct mapped write
    else Page already consumed or proof unavailable
        R->>GPU: Vertex-read → transfer-write barrier
        R->>GPU: Ordered staging copy
        R->>GPU: Transfer-write → vertex-read barrier
    end

    R->>GPU: Record later draw

    R->>GPU: Finish / submit batch
    R->>R: Clear batch read footprint
```

The read footprint belongs to one command-buffer lifetime. Once the batch is finished/submitted at the relevant boundary, the next batch starts with a fresh page-consumption map.

## Tracking activation and retirement

Read-page tracking itself costs CPU time, so PR #87 does not leave it active indefinitely.

The current implementation uses a short window:

```text
VERTEX_READ_TRACKING_IDLE_BATCHES = 16
```

When vertex updates make the optimization relevant, tracking remains active across nearby batches. After 16 completed quiet batches without relevant updates, the bookkeeping can retire and active-batch uploads revert to the conservative staged behavior until the tracking opportunity becomes relevant again.

This adaptive behavior was added because different games expose radically different benefit/cost ratios.

## Workload dependence

Historical diagnostics showed why this cannot be judged from one title.

Approximate trace counts from an earlier PR #87 source state:

| Workload | Pages marked | Direct copies | Interpretation |
| --- | ---: | ---: | --- |
| PGR2 | ~3.81 million | ~62 | Heavy tracking work for almost no direct-write opportunity |
| Morrowind | ~429,090 | ~27,649 | Large number of writes can actually avoid the staged path |

A mechanism that helps Morrowind may be nearly useless in PGR2 while still adding page-marking and branch overhead. This led to gating/retirement work rather than simply keeping tracking permanently enabled.

## Render-pass measurements

One trace-only Morrowind GPU-span capture on a PR #87 product head classified main-GPU time approximately as:

| Region | Time | Share |
| --- | ---: | ---: |
| Inside render passes | 1,711.548 ms | 73.84% |
| Around ordered staged copies | 375.501 ms | 16.20% |
| Outside both | — | 9.96% |

The same capture counted roughly:

```text
61,718 render passes
57,702 ordered copies
```

### What 73.84% does **not** mean

It does **not** mean 73.84% of GPU time is removable render-pass overhead.

Most time inside a render pass is expected to be useful drawing. The result says that render-pass behavior is a dominant region and that pass-break frequency is worth studying. Separating useful draw execution from begin/end, barriers, attachment transitions, and command-buffer lifetime costs requires more targeted measurements.

Likewise, the 16.20% ordered-copy region is evidence of a material synchronization region in that workload, not a promise that all of it disappears when some pages use the direct path.

## Surface coherency interaction

Vertex data can overlap or depend on VRAM that is also represented by renderer surface state. The current `pgraph_vk_update_vertex_ram_buffer()` path can request surface download/readback before consuming guest memory.

That means the “fresh page” proof is not the only correctness requirement. The renderer must also ensure that guest-visible memory is itself current before it is copied into the vertex mirror.

PR #87 therefore inherits and depends on surrounding vertex/surface coherency work. A direct-write optimization is only valid after the source bytes are known to be the correct bytes.

## Command-buffer rollover cases to test

The hardest correctness boundaries are not the common straight-line case. Validation should intentionally cover:

- preparation that finishes the previous batch before the draw is recorded;
- a page dirtied before its first draw in the new batch;
- a page dirtied after an earlier draw consumed it;
- multiple writes to the same page within one batch;
- staging-buffer exhaustion and forced finish;
- command-buffer rollover immediately around a dirty update;
- surface overlap/readback before vertex consumption;
- buffer growth/replacement lifetime;
- different vertex-fetch spans sharing a page;
- renderer teardown with pending work.

A page bitmap without these lifetime tests can look correct in ordinary scenes while still allowing a rare ordering violation.


## Why this problem exists in the host implementation

NV2A hardware and a Vulkan command buffer do not have identical memory-lifetime machinery. The guest expects draws to consume the correct VRAM bytes in command order; xemu must recreate that ordering using host buffers, recorded commands, barriers and submissions.

```mermaid
flowchart TD
    A[Guest writes VRAM] --> B[NV2A ordering contract]
    B --> C{xemu Vulkan realization}
    C --> D[Mapped mirror write]
    C --> E[Ordered staging copy + barriers]
    D --> F[Recorded host draw reads correct version]
    E --> F
```

The render-pass break created by an ordered copy is therefore **host-side translation overhead**, not a guest command saying “end a Vulkan render pass.” Direct-write/versioning research is valid precisely because xemu may change this host mechanism while preserving the same NV2A byte/order contract.

## Performance model

The optimization exchanges one kind of work for another.

### Ordered staged path

Costs can include:

- staging allocation/copy;
- cache flush of staging allocation;
- two pipeline barriers;
- `vkCmdCopyBuffer`;
- transition into nondraw commands / render-pass break;
- possible command-buffer finish when staging capacity is exhausted.

### Direct fresh-page path

Costs can include:

- tracking vertex ranges;
- marking page footprints;
- checking dirty page ranges;
- host `memcpy` into mapped memory;
- later visibility synchronization required by the surrounding batch-finishing path.

The direct path wins only where avoided GPU/command-buffer disruption outweighs the CPU bookkeeping.

## Related Development

### PR #87 — avoid vertex-copy pass breaks on fresh pages

[PR #87](https://github.com/Mainkill1/xemu/pull/87) is the active implementation/research reference for this architecture.

The current head retains the core rule:

```text
page unread by all earlier draws in active batch
    → direct mapped update eligible

page already consumed, or proof unavailable
    → preserve ordered staged copy
```

It also retains the 16-quiet-batch tracking retirement policy.

Current development status: **Draft / HOLD**. Functional coverage has expanded substantially, but the PR still has performance and lifetime qualification gates. The current PR records adverse PGR2 p99 behavior versus its parent in matched runs, while Morrowind fixed-scene runs have shown gains on some source-equivalent comparisons. Those results are workload-specific and are not a whole-emulator speedup claim.

The PR also retains surrounding vertex/surface coherency repair from its parent, so historical numbers from earlier source heads must not be treated as exact-current-head qualification.

## Relationship to shader work

Shader compilation is not the only source of Vulkan frame-time tails.

[[Vulkan Shader Binding & Compilation|Vulkan-Shader-Binding-and-Compilation]] documents CPU-side shader/pipeline preparation stalls. [[Vulkan Ubershader & Hybrid Specialization|Vulkan-Ubershader-and-Hybrid-Specialization]] documents a latency-hiding route for first-seen admitted fragment state.

Vertex-RAM coherency attacks a different dependency:

```text
shader path
    first-seen program state → compilation / pipeline preparation

vertex path
    guest memory changes → preserve ordering with already-recorded GPU reads
```

Both ultimately matter because the renderer cannot issue future work until required state and memory dependencies are satisfied.

## See also

- [[Vulkan Performance|Vulkan-Performance]]
- [[Vulkan Shader Binding & Compilation|Vulkan-Shader-Binding-and-Compilation]]
- [[Vulkan Ubershader & Hybrid Specialization|Vulkan-Ubershader-and-Hybrid-Specialization]]
