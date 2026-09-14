# Development

This page separates **current architecture** from **active experiments** and **closed research**.

Architecture pages describe the code a developer should expect on `main`. Pull requests appear here when they are useful implementation history, ongoing research, or evidence for a design decision.

**Status snapshot:** 2026-09-13. Always use the linked PR as the final source of truth for current head and merge state.

## Current merged foundations

These changes are part of current `main` and may be referenced as current behavior in architecture pages.

| PR | Area | Current architectural effect | Read next |
| --- | --- | --- | --- |
| [#70 — persistent Vulkan shader artifacts](https://github.com/Mainkill1/xemu/pull/70) | Vulkan shaders | Adds bounded persistent SPIR-V reuse for previously encountered exact shader source/configuration | [[Vulkan Renderer|Vulkan-Renderer]], [[Shader Binding & Compilation|Vulkan-Shader-Binding-and-Compilation]] |
| [#75 — exact Vulkan adapter selection/reporting](https://github.com/Mainkill1/xemu/pull/75) | Vulkan device selection | Makes renderer GPU selection/reporting explicit enough to verify the actual physical device | [[Vulkan Renderer|Vulkan-Renderer]] |
| [#76 — cross-adapter presentation fallback](https://github.com/Mainkill1/xemu/pull/76) | Presentation | Adds a bounded host-copy path when Vulkan rendering cannot safely share external memory with the OpenGL presenter | [[Vulkan Renderer|Vulkan-Renderer]], [[OpenGL vs Vulkan|Graphics-Backend-Comparison]] |
| [#80 — guarded warm texture reuse](https://github.com/Mainkill1/xemu/pull/80) | Vulkan textures | Reuses unchanged texture bindings only when effective source/DMA identity and freshness remain compatible | [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]], [[Vulkan Renderer|Vulkan-Renderer]] |

## Active Vulkan research

### PR #71 — Ubershader & hybrid specialization

**State:** open draft / HOLD.  
**Documented head:** `8a280999ed782af6ffe26158aff9718ac3426d94`; product-code change `f3716a5a5cc5da14d12d644582f7755b12f87ef5`.

[PR #71](https://github.com/Mainkill1/xemu/pull/71) researches how to execute an admitted fragment-combiner state through an already executable fallback while the exact specialized graphics pipeline is prepared asynchronously.

Implemented concepts:

- Fail-closed runtime-combiner admission and a fixed 448-byte control ABI.
- Side-effect-free shader-binding and graphics-pipeline readiness probes.
- Specialized selection only when the exact binding **and** graphics pipeline are ready.
- Separate speculative and draw-required GLSL compiler lanes.
- Bounded graphics-pipeline worker with deeply owned Vulkan recipe inputs.
- Module completion that does not promote by itself.
- Generation, ticket and exact-key checks before renderer publication.
- Opt-in slow-frame attribution for compiler, module, layout, render-pass, pipeline and resource events.

Current limitations under investigation:

- fallback resource rollover is still represented too conservatively and can redirect a usable fallback to the synchronous specialized path;
- stable fallback draws still need a cheaper reuse path and more aggressive specialized-first short circuiting;
- pipeline-layout creation, render-pass lookup and some module materialization remain on the renderer thread;
- pipeline jobs do not yet reserve future cache-publication capacity;
- pipeline failures do not yet have the same retained retry/backoff policy as shader work;
- exact-head gameplay, full XISO, Vulkan validation and retail performance remain unqualified.

The earlier module-first promotion model is superseded. A specialized module is not an executable draw route; promotion requires the complete exact specialized graphics pipeline.

Do not describe the feature as an established performance win. Earlier tested heads retained adverse cold tails, including isolated >80 ms events whose owner has not been proven on the current code.

Read: [[Ubershader & Hybrid Specialization|Vulkan-Ubershader-and-Hybrid-Specialization]] and [[Hybrid Shader Research Guide|Hybrid-Shader-Research-Guide]].

### PR #83 — Descriptor-capacity interaction

**State:** open draft / HOLD.

[PR #83](https://github.com/Mainkill1/xemu/pull/83) investigates Vulkan descriptor/uniform capacity and the submission/finish behavior caused when the current resource pool is exhausted.

The important result is methodological: removing one local `finish` reason did not prove a throughput win because the same dependency could move to another later submission/fence boundary.

Read: [[Vulkan Renderer|Vulkan-Renderer]] and [[Performance Methodology|Performance-Methodology]].

### PR #85 — Surface / vertex freshness

**State:** open draft / HOLD.

[PR #85](https://github.com/Mainkill1/xemu/pull/85) addresses cases where vertex data can overlap GPU-authored surfaces and guest memory may not yet contain the newest bytes.

The correctness question is:

```text
Before CPU-side vertex decoding or upload,
is guest memory definitely authoritative for the exact fetched range?
```

If not, surface readback/coherency must happen before consuming the data.

Read: [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]] and [[Vertex Uploads & Render-Pass Lifetime|Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]].

### PR #87 — Fresh-page direct vertex writes

**State:** open draft / HOLD.

[PR #87](https://github.com/Mainkill1/xemu/pull/87) researches direct mapped writes into the Vulkan vertex-RAM mirror when the active command buffer has not already recorded a draw that reads those pages.

The safety rule is lifetime-based, not merely “use `memcpy` instead of staging”:

```text
page unread by all earlier recorded draws in active batch
    → direct mapped write may be safe

page already consumed by an earlier recorded draw
    → preserve ordered staging copy/barriers
```

Morrowind exposes a meaningful opportunity, while PGR2 can pay bookkeeping cost for very little direct-copy benefit. Current performance qualification remains mixed.

Read: [[Vertex Uploads & Render-Pass Lifetime|Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]].

### PR #88 — Graphics command-state reuse

**State:** open draft / HOLD.

[PR #88](https://github.com/Mainkill1/xemu/pull/88) investigates reusing graphics command state across render-pass restarts rather than replaying state more broadly after every pass break.

The experiment is useful because it targets CPU command-recording overhead without assuming render-pass GPU time itself is removable. Current results remain adverse/mixed for at least part of the tested Morrowind workload, so it remains research rather than current architecture.

Read: [[Vulkan Renderer|Vulkan-Renderer]] and [[Vulkan Performance|Vulkan-Performance]].

### PR #89 — Bounded immutable vertex versions

**State:** open draft.

[PR #89](https://github.com/Mainkill1/xemu/pull/89) extends the vertex-lifetime work toward bounded immutable versions rather than relying only on rewriting a shared mirror.

The architectural question is whether xemu can let earlier recorded draws retain the bytes they were supposed to consume while later guest writes advance to a new version without forcing the same ordered-copy/pass-break path.

This sits on top of the #85/#87 correctness work and should be read as stacked research.

Read: [[Vertex Uploads & Render-Pass Lifetime|Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]].

## Active timing research

### PR #81 — Explicit PTIMER deadlines

**State:** open draft / HOLD.

[PR #81](https://github.com/Mainkill1/xemu/pull/81) experiments with a more explicit NV2A PTIMER scheduling state machine.

The candidate separates:

- Guest-visible PTIMER state.
- Derived virtual-clock deadline.
- Whether a host `QEMUTimer` is armed.
- Whether the next operation should keep, cancel, or replace the queued deadline.
- Phase-aware conversion/rounding of future alarm ticks.

This is not current-main PTIMER architecture. Retail qualification remains mixed, including adverse OpenGL Morrowind evidence, so the branch remains HOLD.

Read: [[Clocks & Timers|Timing-Clocks-and-Timers]].

## Closed diagnostic / negative research

Closed research still belongs in the Wiki when it established a useful architectural fact.

| PR | State | What it established | Read next |
| --- | --- | --- | --- |
| [#68 — classify Vulkan shader-module misses](https://github.com/Mainkill1/xemu/pull/68) | Closed, unmerged diagnostic | The primary reproduced PGR2 hitch included genuinely first-seen shader sources; pipeline misses, binding misses and compiler calls must be measured separately | [[Shader Binding & Compilation|Vulkan-Shader-Binding-and-Compilation]] |
| [#54 — TCG return attribution](https://github.com/Mainkill1/xemu/pull/54) | Closed diagnostic | Provided evidence for classifying why translated CPU execution returned to the TCG dispatcher | [[CPU & vCPU Execution|CPU-and-vCPU-Execution]] |
| [#55 — STI interrupt-shadow chaining](https://github.com/Mainkill1/xemu/pull/55) | Closed, unmerged / HOLD | Tested a CPU-dispatch optimization around x86 STI interrupt-shadow semantics; correctness boundaries prevented treating fewer exits as automatically safe | [[CPU & vCPU Execution|CPU-and-vCPU-Execution]] |
| [#92 — live renderer reinitialization experiment](https://github.com/Mainkill1/xemu/pull/92) | Closed, unmerged negative experiment | Showed that live renderer reset is coupled to framebuffer/UI ownership and synchronization; destroying/recreating the renderer is not an isolated settings operation | [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]] |


## Track implementation limitations like architecture

Source-level shortcuts and incomplete models should not disappear into code comments when they can change compatibility or profiling conclusions.

Promote a limitation into the relevant architecture page when it is one of:

- a guest-visible no-op or fixed-value register;
- a synchronous shortcut for physically asynchronous hardware;
- a host-backend coupling that changes pacing or completion;
- a device/function stub;
- an assertion that handles guest input more strongly than hardware would;
- a compatibility workaround that future cleanup could accidentally remove;
- a fast path whose safety depends on a non-obvious invariant.

The durable documentation should describe the boundary by subsystem. An issue/PR can then reference that documented boundary when attempting to improve it.

See [[Hardware Fidelity & Emulation Boundaries|Hardware-Fidelity-and-Emulation-Boundaries]].

## How development pages should reference PRs

A Wiki page should normally say:

```text
This is how the subsystem works.

Related Development
- PR #NN investigates changing this boundary because ...
- Current status: Draft / Hold / Merged / Closed diagnostic.
```

Avoid organizing permanent documentation as:

```text
PR 71
PR 81
PR 87
```

PR numbers are implementation history. The durable subject is the subsystem and its data flow.

## Status vocabulary

| Label | Meaning in this Wiki |
| --- | --- |
| Merged / current | Behavior is present on current main and can be documented as architecture |
| Draft | Implementation/research exists but is not accepted mainline behavior |
| HOLD | One or more correctness/performance/qualification blockers remain |
| Diagnostic | Instrumentation/evidence branch intended to classify behavior, not ship |
| Historical | Measurement or implementation belongs to an older exact source state |
| Negative experiment | Useful result showed the proposed route was not beneficial/safe enough to continue in that form |

## Evidence discipline

When a PR changes rapidly, the PR body and evidence repository should identify:

- Exact tested head.
- Executable/build hash.
- Reference source.
- Workload seed.
- Instrumented versus normal build.
- Correctness gates.
- Performance gates.
- Historical results that no longer qualify the current head.

A new commit does not automatically inherit an earlier PASS. See [[Performance Methodology|Performance-Methodology]].

## Architecture index

- [[System Architecture|System-Architecture]]
- [[CPU & vCPU Execution|CPU-and-vCPU-Execution]]
- [[Clocks & Timers|Timing-Clocks-and-Timers]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]
- [[OpenGL Renderer|OpenGL-Renderer]]
- [[Vulkan Renderer|Vulkan-Renderer]]
- [[OpenGL vs Vulkan|Graphics-Backend-Comparison]]
