# Performance

<!-- PERFORMANCE_LIFECYCLE_INDEX_START -->
## Performance lifecycle

| State | Use it for |
| --- | --- |
| [[Implemented|Performance-Implemented]] | Code that exists in current `main`. |
| [[Researched|Performance-Researched]] | Evidence-bearing work not in current `main`. |
| [[Unproven|Performance-Unproven]] | Source-backed ideas still waiting for runtime proof. |

Start with lifecycle, then open the detailed mechanism page for flows, guards, risks and tests.
<!-- PERFORMANCE_LIFECYCLE_INDEX_END -->


Performance documentation is organized by **measurement method and subsystem**, not by pull-request number.

## Start here

| Goal | Page |
| --- | --- |
| Run or review a trustworthy performance comparison | [[Performance Methodology|Performance-Methodology]] |
| Understand CPU/vCPU hot paths | [[CPU & vCPU Execution|CPU-and-vCPU-Execution]] |
| Understand timer/wakeup costs | [[Clocks & Timers|Timing-Clocks-and-Timers]] |
| Understand shared graphics work | [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]] |
| Investigate Vulkan-specific costs | [[Vulkan Performance|Vulkan-Performance]] |
| Compare OpenGL and Vulkan behavior | [[OpenGL vs Vulkan|Graphics-Backend-Comparison]] |

## Performance layers

A frame or guest-progress interval can contain work from multiple independent systems:

```mermaid
flowchart LR
    A[vCPU / TCG] --> B[Guest device interaction]
    B --> C[PFIFO / PGRAPH]
    C --> D[Renderer CPU work]
    D --> E[Host GPU work]
    E --> F[Synchronization / completion]
    F --> G[Presentation / guest-visible progress]
```

An optimization is only useful if it reduces the total dependency that matters to the workload. Moving a wait from `draw_flush` to report retirement, or moving shader work from xemu into a driver call, is not automatically a net improvement.

## Primary regions to classify

| Region | Examples |
| --- | --- |
| CPU execution | Generated guest code, TB lookup/dispatch, translation, TLB/memory helpers |
| Device/timing | MMIO, timer-list work, callbacks, IRQ transitions, host wait precision |
| Shared NV2A | Pushbuffer parsing, PGRAPH state changes, texture/surface decisions |
| OpenGL renderer | Program binding, GL state churn, surface readback, `glFinish`, driver CPU time |
| Vulkan renderer | Shader compilation, pipeline creation, descriptors, render-pass lifetime, barriers, queue/fence waits |
| Presentation | GPU selection, shared external memory, host-copy transport, VSync/compositor effects |

## Measurements are not interchangeable

The following can all be useful, but answer different questions:

- Host CPU samples.
- Host GPU timestamp spans.
- Guest frame intervals.
- NV2A display-write cadence.
- Report/query completion cadence.
- Presented host FPS.
- XISO test duration.

A result must state which one it uses. For example, **NV2A display writes are a guest-progress proxy, not proof of host-presented FPS**.


## Fidelity-aware profiling

Before treating a hot or cold subsystem as representative of Xbox hardware cost, classify its emulation boundary.

```mermaid
flowchart TD
    A[Measured host cost] --> B{What produced it?}
    B --> C[Guest architectural work]
    B --> D[Emulator translation/bookkeeping]
    B --> E[Host API/driver work]
    B --> F[Approximation/stub with omitted hardware work]
    B --> G[Compatibility workaround]
    C --> H[Potential guest workload bottleneck]
    D --> I[Potential emulator optimization]
    E --> J[Host-backend / synchronization investigation]
    F --> K[Do not infer physical hardware cost]
    G --> L[Preserve workaround semantics before optimizing]
```

Examples: synchronous SMBus makes board-management transactions artificially cheap relative to bit-level hardware timing; SDL queue pacing can make APU waits host-dependent; a register-only video encoder omits major physical work; Vulkan pipeline creation can make a guest state transition expensive for reasons that do not exist as a Vulkan concept on NV2A.

See [[Hardware Fidelity & Emulation Boundaries|Hardware-Fidelity-and-Emulation-Boundaries]].

## Research pages

The current Vulkan research sequence remains documented in depth:

1. [[Shader Binding & Compilation|Vulkan-Shader-Binding-and-Compilation]] — classify synchronous shader/module/pipeline work.
2. [[Ubershader & Hybrid Specialization|Vulkan-Ubershader-and-Hybrid-Specialization]] — research a fallback path for genuinely unseen specialization.
3. [[Vertex Uploads & Render-Pass Lifetime|Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]] — reason about buffer freshness, ordered copies, pass splitting, and synchronization.

These are architecture/performance investigations, not a list of automatically accepted optimizations. Current PR state is summarized under [[Development]].
## Debugging lag and hot paths

[[Debugging Lag & Hot Paths|Debugging-Lag-and-Hot-Path-Analysis]] documents the practical investigation path used in this fork: optimized Release reproduction, matched DWARF symbolization, broad thread/hot-path attribution, narrow diagnostic instrumentation, and uninstrumented Release A/B acceptance.
<!-- HOTPATH_REDESIGN_XLINK_START -->
## Hot-path shortcut system

[[Hot-Path Shortcuts|Hot-Path-Shortcuts]] catalogs the implemented, planned and held routes. [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]] defines the separate functional, live ABBA/BAAB, persistent-cache, restart-latched and live-invalidation experiment protocols.
<!-- HOTPATH_REDESIGN_XLINK_END -->

<!-- PERFORMANCE_TAXONOMY_XLINK_START -->
## Performance mechanism taxonomy

[[Performance Optimization Catalog|Performance-Optimization-Catalog]] separates guarded shortcuts from caches, prepared work, structural changes, resource policies and alternate execution. A setting or magic size does not by itself make a mechanism a shortcut.
<!-- PERFORMANCE_TAXONOMY_XLINK_END -->
