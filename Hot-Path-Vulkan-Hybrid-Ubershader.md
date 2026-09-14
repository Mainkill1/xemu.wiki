# Vulkan Hybrid Ubershader

<!-- PERFORMANCE_CLASSIFICATION_START -->
> **Mechanism class:** Alternate execution / fallback strategy — not a shortcut
>
> **Why:** The ubershader is a complete alternate implementation of fragment-combiner semantics while exact specialization is built.
>
> **General/reference route:** Synchronous specialized shader and graphics-pipeline route.
>
> **Validity basis:** Semantic admission, complete fallback coverage, bounded workers, and renderer-thread publication of a complete specialized pipeline.
>
> **Safety note:** Differential semantic and lifecycle proof, not merely a bypass counter.
<!-- PERFORMANCE_CLASSIFICATION_END -->


## Status

| Field | State at reviewed `main` |
| --- | --- |
| Underlying optimization | **Implemented**, merged PR #71 |
| Advanced control | **Implemented**, `Vulkan ubershader` |
| Default | Off |
| Apply boundary | Restart-latched at Vulkan renderer creation |
| Reference route | Existing specialized shader/pipeline path |
| Evidence counters | Hybrid trace exists; shared #94 artifact is not implemented |
| Qualification | Focused/XISO correctness passed; exact-head retail benefit incomplete and mixed |
| Reviewed source | `322986f4c5502b3fa887a9605ac8cd88e9b2c579`, 2026-09-14 |
| Dependencies | PR #70 persistent SPIR-V cache; PR #68 bottleneck attribution |

## Summary

The normal Vulkan route specializes fragment-combiner state into exact generated shaders and graphics pipelines. Specialized code is efficient once available, but a genuinely new admitted state can make the current draw wait for source generation, glslang, module creation, reflection, layout construction, and pipeline creation.

The hybrid ubershader provides a complete general fragment-combiner executable for supported states. When that fallback family is already ready, xemu can draw the new state immediately with runtime control data while bounded workers build the exact specialized shader and complete graphics pipeline. The renderer promotes the state only after the entire specialized pipeline is safely published.

It is not a replacement for specialization. It is a latency fallback intended to move eligible first-seen work away from the current draw.

## Why It May Help

The target is cold tail latency rather than steady-state shader throughput:

```text
first use of an admitted state
× synchronous specialized shader/pipeline construction
```

PR #68 observed PGR2 slow frames with roughly 24–25 ms in shader binding and 12–14 ms in graphics-pipeline creation. A ready ubershader can replace the current-draw dependency on exact specialization, allowing the draw to proceed while workers prepare the specialized route.

It helps only when:

- the state is supported by the ubershader semantics;
- the complete fallback pipeline is already usable;
- the exact specialized pipeline is not ready;
- background work does not create a larger CPU/driver/resource bottleneck;
- the workload is sensitive to first-seen stalls rather than another path.

## Observed in xemu

PR #71 merged after focused runtime/compiler/pipeline-worker tests and full XISO correctness. Historical diagnostics established a real shader/pipeline stall mechanism, and route instrumentation showed that the hybrid and unchanged-work paths were exercised.

The exact-head performance record remains deliberately limited. One warm-XISO Hybrid-On result was adverse, another shortcut-enabled warm run recovered part of that loss, and no complete exact-head Vulkan PGR2/Morrowind retail comparison was completed before owner-approved merge. The page therefore classifies the route as implemented and experimentally useful—not as a proven universal speedup.

## External Precedent

**Direct emulator analogue:** Dolphin introduced ubershaders to eliminate shader-compilation stutter by interpreting guest GPU state in a general shader while specialized shaders become available: [Dolphin Ubershaders](https://dolphin-emu.org/blog/2017/07/30/ubershaders/).

**Direct operating analogue:** Dolphin's performance guide describes Hybrid Ubershaders as using the general shader only where specialized shaders are not ready, then switching to the specialized result in the background: [Dolphin performance guide](https://blog.dolphin-emu.org/docs/guides/performance-guide/).

The precedent supports the architecture, not automatic portability of performance. Dolphin documents GPU/driver-specific costs and pipeline-swap behavior; xemu must qualify its NV2A semantics and Vulkan pipeline ownership independently.

## Emulation Boundary

```text
Xbox NV2A fragment-combiner state
    ↓
xemu effective shader state and admitted controls
    ↓
host Vulkan realization
specialized generated shader OR general ubershader + control UBO
    ↓
required guest-visible fragment result
```

The Xbox has no SPIR-V, Vulkan pipeline, background compiler, or ubershader policy. Those are xemu host mechanisms that must produce equivalent NV2A output.

## Code and Ownership Map

| Location | Role | Owner |
| --- | --- | --- |
| `hw/xbox/nv2a/pgraph/glsl/psh-uber.c` | General fragment-combiner implementation | Build/source generation |
| `vk/shaders.c` | Shader keys, modules, ubershader controls, compiler jobs, completion adoption | Renderer thread + bounded compiler workers |
| `vk/draw.c` | Route/pipeline selection, complete pipeline creation/publication | Renderer thread + pipeline builder |
| `vk/hybrid-policy.c` and related headers | Admission and fallback/specialized decision | Pure policy / renderer |
| `vk/hybrid-compiler.c` | Required/speculative compile lanes | Worker threads |
| `vk/hybrid-pipeline-builder.c` | Complete specialized pipeline construction | Bounded worker |
| `vk/renderer.h` | Runtime state, queues, work ownership | Renderer |
| `ui/xemu-tweaks.[ch]` | Restart-latched enable bit | UI/startup publishes |

Only the renderer thread mutates live shader/pipeline caches and active route state. Workers own immutable request inputs and return completed results.

## Actual Current Flow

```mermaid
flowchart TD
    A[Draw needs effective fragment state] --> B[Process completed compiler/pipeline work]
    B --> C[Build exact specialized key]
    C --> D{Complete specialized pipeline ready?}
    D -->|Yes| S[Use specialized route]
    D -->|No| E{Hybrid enabled and state admitted?}
    E -->|No| R[Build specialized shader/pipeline synchronously]
    E -->|Yes| F{Complete ubershader fallback ready?}
    F -->|No| R
    F -->|Yes| G[Build/validate runtime control packet]
    G --> H[Use ubershader pipeline for current draw]
    H --> I[Queue bounded specialized compile if not pending]
    I --> J[Worker creates module/result]
    J --> K[Pipeline worker builds complete specialized pipeline]
    K --> L[Renderer adopts only after safe cache/lifetime checks]
    L --> S
    S --> M[Later draws use exact specialization]
    R --> M
```

A module-only completion is not enough. The fallback remains selected until the exact specialized graphics pipeline is complete and publishable.

## Maintained Reference Flow

```mermaid
flowchart TD
    A[New effective shader state] --> B[Generate exact stage source]
    B --> C[Persistent/process cache lookup where applicable]
    C -->|Miss| D[Compile synchronously]
    C -->|Hit| E[Materialize shader module]
    D --> E
    E --> F[Reflect layout and create pipeline layout]
    F --> G[Create graphics pipeline synchronously]
    G --> H[Bind and draw]
```

Hybrid Off retains this path. Unsupported states also remain on the specialized route.

## Eligibility and Protected Invariants

| Invariant | Why required | Failure if weakened |
| --- | --- | --- |
| State must be admitted by ubershader policy | General shader supports a bounded semantic domain | Wrong fragment-combiner result |
| Control ABI must match shader | Runtime state drives interpretation | Misdecoded stages/constants |
| Complete fallback pipeline must exist | A shader module alone cannot draw | Mid-draw construction or invalid bind |
| Specialized takeover waits for complete pipeline | Module readiness is not pipeline readiness | New stall or partial state |
| Worker requests own immutable inputs | Guest/renderer state continues changing | Compile wrong state or use-after-free |
| Renderer owns cache publication | LRU/lifetime state is single-owner | Cache races and pipeline destruction in use |
| Active pipeline cannot be evicted | Recorded draws still reference it | GPU use-after-free |
| Dynamic uniforms/controls still update | Route reuse does not freeze dynamic state | Visually stale draw |
| Unsupported/hybrid-off fallback remains | Correctness route must always exist | Crash or missing shader |

“Enable ubershader” means permit the fallback after admission and readiness—not interpret every possible state regardless of support.

## State, Lifetime, Invalidation, and Fallback

The control is restart-latched because renderer initialization creates descriptor layouts, fallback shader modules/pipelines, compiler queues, and runtime storage around the chosen architecture.

Hybrid work progresses through explicit ownership stages:

```text
immutable request
    -> compiler worker result
    -> pipeline-builder result
    -> renderer-thread adoption
    -> LRU/live binding
```

Shutdown joins workers while device, layouts, modules, and caches still exist. Untaken pipelines and retained modules must be destroyed by the correct owner.

Fallback conditions include unsupported state, disabled hybrid mode, missing fallback pipeline, admission failure, queue/resource shortage, or any construction failure that leaves the exact synchronous path required.

## Expected Profile Signature

A successful cold-stall case should show:

```text
first-seen admitted state
    + ubershader draw count > 0
    + current-draw glslang/pipeline time reduced
    + specialized job queued/completed later
    + promotion on a later draw
    + unchanged output
```

The hypothesis is weakened when:

- the state was already warm;
- fallback was not ready/admitted;
- driver pipeline creation still blocks the renderer;
- background workers contend with the vCPU/render thread;
- ubershader GPU cost dominates;
- local route work falls but p95/p99 does not improve.

## Counters and Evidence

PR #71's hybrid trace is richer than a simple toggle, but a stable evidence summary should include:

| Counter | Unit | Meaning |
| --- | ---: | --- |
| `vk.hybrid.state_requests` | states | Exact states requested |
| `vk.hybrid.specialized_hits` | draws | Complete exact pipeline already ready |
| `vk.hybrid.fallback_draws` | draws | Ubershader route used |
| `vk.hybrid.sync_specializations` | states | Synchronous reference construction |
| `vk.hybrid.compile_queued/completed` | jobs | Worker activity |
| `vk.hybrid.pipeline_queued/completed` | jobs | Complete pipeline activity |
| `vk.hybrid.promotions` | states | Renderer switched to exact pipeline |
| `vk.hybrid.blocked_*` | states | Admission/readiness/resource reasons |
| compile/pipeline CPU time | ns/us | Work moved off the current draw |

Counters must identify cold versus warm cache state and whether `Skip unchanged shader work` was independently enabled.

## Risks and Known Bugs

- A semantic mismatch in the general combiner can render only rare state combinations incorrectly.
- Background compilation can increase CPU/driver contention and worsen tails.
- Pipeline swaps may be expensive on some drivers; Dolphin reports comparable driver sensitivity.
- Publishing a module before its pipeline is ready recreates a current-draw stall.
- Optional jobs must not starve required compiler work.
- Speculative work must not evict useful live pipelines merely to publish a result.
- Shutdown order can leak/destroy pipelines after device teardown.
- A favorable local route count does not prove whole-frame benefit; PR #71 contains mixed/adverse warm observations.
- Ubershader and unchanged-shader fast path are separate controls and must be isolated independently.

See [[PR #71|PR-0071-feature-add-optional-Vulkan-ubershader]], its historical design/trace pages, PR #68, PR #70, and [[Pull Request Lessons|Pull-Request-Lessons]].

## Qualification

1. CPU oracle for all admitted combiner operations and edge cases.
2. Generated control ABI/layout tests.
3. Unsupported-state fallback tests.
4. Compiler queue required/speculative fairness and shutdown tests.
5. Pipeline-builder completion, failure, cancellation, and lifetime tests.
6. Cold first-seen workload proving fallback draw then later promotion.
7. Warm workload proving specialized route and no unnecessary fallback.
8. Hybrid On/Off same-binary Vulkan XISO with matching hashes and zero new VUIDs.
9. PGR2/Morrowind exact-head cold and warm retail cells in balanced order.
10. Host CPU/GPU, RAM/VRAM, compile/pipeline time, p95/p99/max.
11. Renderer teardown, snapshot/lifecycle, and cache-pressure tests.
12. Driver/hardware coverage where pipeline swaps behave differently.

A default-on decision requires repeatable tail improvement on representative titles without semantic, worker-lifetime, resource, or warm-workload regressions. Current evidence does not establish that gate.
