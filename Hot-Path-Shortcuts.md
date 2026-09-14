# Hot-Path Shortcuts

> **Purpose:** Explain xemu's maintained performance shortcuts, their risks, their current implementation status, and where to find the full technical record for each path.
>
> **Reviewed source:** `Mainkill1/xemu` `322986f4c5502b3fa887a9605ac8cd88e9b2c579` on 2026-09-14.
>
> **Important:** An optimization can be implemented while its proposed typed policy, CLI override, route counters, or qualification campaign is still only planned. Every page separates those states.

A hot-path shortcut is a narrowly scoped host-side route that avoids work when xemu can prove that the work is unnecessary, can safely use a cheaper equivalent operation, or can move nonessential work away from the current guest-visible critical path.

It is not a global **fast mode**. It is not permission to bypass emulated Xbox behavior. It is a maintained decision boundary between:

```text
mandatory emulator semantics
    + current state and lifetime proof
    + backend/host capability
    -> optimized route or maintained reference route
```

The operating procedure is documented in [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]]. This page is the system catalog and risk model.

---

## Why Keep Controlled Shortcuts?

A maintained optimized/reference pair provides more than raw speed.

### Same-binary isolation

One executable can exercise the optimized route and its reference route without rebasing, reverting historical commits, or changing unrelated code. This reduces build drift during regression work.

### A truthful fallback

A shortcut can be unavailable on a backend, host, driver, resource state, or guest state. The maintained route gives xemu a conservative result rather than forcing an unsupported optimization.

### Hardware and driver diagnosis

A route that is correct on one GPU or driver may expose a host implementation defect on another. A controlled reference route helps separate guest-state bugs from host API, driver, cache, or timing behavior.

### Long-term revalidation

A shortcut that mattered when introduced may become irrelevant, harmful, or redundant after surrounding code changes. A maintained route allows the project to re-measure the original assumption instead of preserving it by inertia.

### Searchable engineering memory

Each shortcut page records the exact source seam, original evidence, external precedent, protected invariants, known failures, and expected profile signature. This prevents future work from rediscovering the same constraints.

---

## Risks and Concerns

Shortcuts are dangerous when the proof around them is weaker than the work they skip.

### Stale state

A cached texture, shader, surface, pipeline, display image, or vertex mirror may still exist while no longer representing the guest state that originally produced it.

### Incorrect ordering

The same bytes produced eventually are not necessarily equivalent if a report, fence, query, upload, download, interrupt, or presentation step becomes visible in the wrong order.

### Work relocation

A local helper may become cheaper because it moved a wait, compile, allocation, copy, or validation step elsewhere. Fewer calls or less local CPU time do not prove less end-to-end work.

### Tail regressions

A route can improve mean work while worsening p95, p99, or maximum intervals through allocation growth, cache eviction, background competition, driver compilation, or synchronization bursts.

### Race masking

Changing a wait, lock, atomic path, worker schedule, or logging volume may make a race disappear without fixing it. Race-sensitive investigations must remain on optimized Release builds with matched symbols.

### Cache contamination

Persistent shader artifacts, process caches, driver caches, retained display images, and warm allocator state can cross run boundaries. A nominal ABBA sequence is invalid when one cell changes the starting state of the next.

### Unreachable-path results

A setting can be requested while the active backend, capability, guest state, or workload never reaches the route. Zero attempts mean **not tested**, not **no effect**.

### Instrumentation perturbation

Per-call clocks, formatted logs, JSON construction, contended atomics, or file I/O can turn a cheap route into a different workload. Evidence should use owner-local counters and low-frequency snapshots.

### Reference-route rot

A reference path that is never tested can stop being semantically equivalent. A shortcut is maintainable only when both sides retain focused coverage.

---

## Four Failure Categories

| Failure class | Example | Required response |
| --- | --- | --- |
| **Incorrect result** | Stale texture, stale scanout, wrong shader, wrong clock value | Stop performance interpretation and repair correctness |
| **Incorrect ordering** | Fence value published early, missed event wake, readback after CPU consumption | Treat as an emulation/synchronization defect |
| **Invalid experiment** | Wrong effective mode, pending restart, zero route attempts, contaminated cache | Reject the run before calculating percentages |
| **Correct but harmful tradeoff** | Lower CPU use but worse wake tails; lower memory but growth stalls | Report the tradeoff; do not collapse it into one score |

---

## How a Setting Reaches a Hot Path

Current `main` publishes simple controls through an atomic bitmask. Issues #93 and #94 plan a richer requested/effective state and evidence layer while preserving a compact hot-path representation.

```mermaid
flowchart TD
    A[Saved configuration] --> C[Requested setting]
    B[Non-persistent CLI override - planned] --> C
    C --> D[Policy resolver]
    E[Backend / platform / capability] --> D
    F[Startup-latched state] --> D
    D --> G[Descriptive runtime status]
    D --> H[Compact effective bits or modes]
    G --> I[UI and evidence export]
    H --> J[Render / command / wait hot path]
    J --> K[Mandatory guards and state proof]
    K -->|Eligible| L[Policy gate]
    K -->|Ineligible| M[Maintained route]
    L -->|Allowed| N[Optimized route]
    L -->|Disabled| M
```

**Effective** is not merely a label shown in the UI. It is the resolved execution contract published to the worker that owns the path.

---

## Shortcut Classes

The shortcuts do not all share one execution shape.

| Class | Examples | Defining behavior |
| --- | --- | --- |
| **Guarded skip** | Clean texture stages, unchanged shader work | Prove no work is pending, then omit one repeated operation |
| **Retained-result reuse** | Unchanged scanout | Reuse a completed host result while a full lifetime/change key remains valid |
| **Batching** | Bulk packet processing, color-download folding | Process or submit related work together to avoid repeated dispatch/boundaries |
| **Narrow synchronization** | Fast fence polling | Replace a coarse lock only for one proven atomic register contract |
| **Bounded transfer** | Used vertex ranges | Copy only bytes consumed by the draw while retaining complete bounds/coherency checks |
| **Demand-managed storage** | Transient-buffer growth | Start small and grow at safe ownership boundaries rather than reserve worst-case capacity |
| **Fallback execution** | Hybrid ubershader | Use a general executable route while exact specialization is prepared |
| **Layered cache** | Shader caching | Reuse progressively more durable representations; reject safely and compile on miss |
| **Host policy** | Windows short waits | Select a host scheduling strategy while preserving original event semantics |
| **Startup-latched arithmetic** | QPC conversion | Resolve capability/policy once and keep the per-call path minimal |
| **Native host representation** | OpenGL S3TC | Preserve compressed guest payload when host format/layout can represent it directly |

---

## Implemented and Planned Catalog

| Shortcut | Underlying route | A/B control at reviewed `main` | Apply boundary | Evidence status | Primary concern |
| --- | --- | --- | --- | --- | --- |
| [[PGRAPH Bulk Packet Processing|Hot-Path-PGRAPH-Bulk-Packet-Processing]] | **Implemented** | Implemented, default On | Live | Focused valid/malformed packet coverage; historical throughput evidence | Packet order, capacity, partial mutation |
| [[PGRAPH Fast Fence Polling|Hot-Path-PGRAPH-Fast-Fence-Polling]] | **Implemented upstream** | Implemented, default On | Live | Strong historical PGR2 movement; direct poll count missing | Atomic ordering, reset/load visibility |
| [[Vulkan Hybrid Ubershader|Hot-Path-Vulkan-Hybrid-Ubershader]] | **Implemented** | Implemented, default Off | Restart | Correctness passed; exact-head retail benefit incomplete/mixed | Shader semantics, worker/pipeline lifetime, background cost |
| [[Vulkan Skip Unchanged Shader Work|Hot-Path-Vulkan-Unchanged-Shader-Work]] | **Implemented** | Implemented, default Off | Live | Large local route reduction; limited end-to-end movement | Stale effective inputs or incomplete executable state |
| [[Vulkan Color-Download Folding|Hot-Path-Vulkan-Color-Download-Folding]] | **Implemented** | Implemented, default On | Live | Favorable historical PGR2 sample; not freshly isolated on main | Producer ordering, unsupported depth/stencil cases |
| [[Vulkan Bounded Vertex Uploads|Hot-Path-Vulkan-Bounded-Vertex-Uploads]] | **Implemented** | Implemented, default On | Live | Historical provenance; current-main isolated result absent | Fetch bounds, remap, surface coherency |
| [[Vulkan Transient-Buffer Growth|Hot-Path-Vulkan-Transient-Buffer-Growth]] | **Implemented** | Implemented, default On | Restart | Large historical memory reduction; speed near neutral | Growth stalls, mapping/lifetime, requirement recomputation |
| [[OpenGL Native S3TC Upload|Hot-Path-OpenGL-Native-S3TC]] | **Implemented** | Implemented, default On | Restart | Focused control coverage; broad toggle benefit not isolated | Format/layout/cubemap/border correctness |
| [[Windows Short-Wait Policy|Hot-Path-Windows-Short-Waits]] | **Implemented boolean route** | Implemented boolean, default On; typed policy planned #98 | Live | Focused host API/fault tests | Original-handle readiness, cancellation, wake tails |
| [[Vulkan Shader Caching|Hot-Path-Vulkan-Shader-Caching]] | **Implemented** | Current boolean; three-mode policy planned #97 | Mixed/live + startup state | Persistent exact-source path qualified; cache layers easily confused | Key completeness, artifact rejection, cold/warm contamination |
| [[Vulkan Clean Texture-Stage Skipping|Hot-Path-Vulkan-Clean-Texture-Stages]] | **Implemented** | **Planned #95** | Planned Live | Route exists; planned counters/control absent | Side-effectful dirty checks, DMA/palette/source invalidation |
| [[Vulkan Unchanged Scanout Reuse|Hot-Path-Vulkan-Unchanged-Scanout]] | **Implemented** | **Planned #96** | Planned Live + invalidation | Source-confirmed; planned counters/control absent | Surface lifetime, pending uploads, stale completed image |
| [[Windows QPC Clock Conversion|Hot-Path-Windows-QPC-Conversion]] | **Implemented** | **Planned developer diagnostic #99** | Planned Restart | Arithmetic path live; same-binary control absent | Lossless divisibility, overflow, hot-read overhead |

The proposed typed policy/evidence foundation is tracked by issues #93 and #94. The coordinated rollout and qualification matrix are tracked by issue #100 and [[Advanced Shortcut Planned Testing|Advanced-Shortcut-Planned-Testing]].

---

## Research and HOLD Work Is Not a Normal Shortcut

The following areas are intentionally not presented as ordinary Advanced controls:

| Work | Status | Why it remains separate |
| --- | --- | --- |
| Descriptor-capacity experiment (PR #83) | HOLD | A removed finish can merely relocate the same completion dependency |
| Vertex/surface freshness repair (PR #85) | Correctness draft/HOLD | Stale vertex data must never become a user-selectable performance mode |
| Direct mapped vertex writes (PR #87) | Stacked experiment | Safe only when no recorded draw can observe overwritten bytes |
| Bounded vertex versions (PR #89) | Stacked draft/HOLD | Requires immutable version lifetime, stale-mirror recovery, and broader qualification |
| Render-pass command-state reuse (PR #88) | Negative performance result | Morrowind worsened in both orders despite local state-replay reduction |
| Renderer reinitialization (PR #92) | Negative/blocker evidence | UI/framebuffer ownership prevents treating renderer reset as a local switch |

Search [[Pull Request Lessons|Pull-Request-Lessons]] before creating a new control around these areas.

---

## Protected Invariants Are Never Shortcut Toggles

The following work can be expensive but is part of the emulator's correctness contract:

- DMA remap and source-address revalidation;
- texture and palette dirty-state publication;
- surface overlap and GPU-authored readback before CPU consumption;
- complete strided vertex-fetch bounds;
- failed bind/retry state;
- surface, buffer, pipeline, and display lifetime generations;
- scanout dimensions, pitch/line offset, scale, interlace, PVIDEO, and pending-upload guards;
- capability, extension, UUID, format, and memory-property checks;
- original event-handle readiness and timer failure fallback;
- QPC divisibility proof before exact multiplication;
- report/query/fence ordering and guest-visible synchronization.

A setting may force the maintained conservative route. It may not force the optimized route past an invariant.

---

## Where to Go Next

- Use [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]] to design and validate an experiment.
- Use [[Debugging Lag & Hot Paths|Debugging-Lag-and-Hot-Path-Analysis]] to identify the parent bottleneck first.
- Use [[Debugging Tools & Commands|Debugging-Tools-and-Commands]] for WPR/WPA, `xperf`, DWARF, `addr2line`, and counter analysis.
- Use [[Pull Request Lessons|Pull-Request-Lessons]] for previous attempts, regressions, and durable constraints.
- Use [[Advanced Shortcut Planned Testing|Advanced-Shortcut-Planned-Testing]] for the planned #93–#100 implementation program.
<!-- PREPARED_WORK_CANDIDATES_START -->
## Additional prepared-work candidates

> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`  
> **Evidence status:** Source-backed hypotheses, not measured speedups. These pages document how to prove or reject each idea before a permanent control or product path is accepted.

The previous hierarchy concentrated on implemented shortcuts and their maintained reference routes. The additional audit found eleven different opportunities to prepare information once and reuse it when dependencies remain valid.

| Candidate | Prior Wiki coverage | Technical page | Current status | Primary risk |
| --- | --- | --- | --- | --- |
| Texture image/sampler separation | Partial adjacency only: clean-stage reuse does not split cache identity | [[Texture Image & Sampler Separation|Hot-Path-Vulkan-Texture-Image-Sampler-Separation]] | Research candidate | Representation/lifetime key errors |
| 12-bit attenuation lookup | Not previously documented | [[Audio Attenuation Lookup|Hot-Path-Audio-Attenuation-Lookup]] | Research candidate | Floating-point equivalence/publication |
| Prepared voice controls/filter coefficients | Not previously documented | [[Prepared Voice Controls|Hot-Path-Audio-Prepared-Voice-Control]] | Research candidate | Direct guest-memory updates and history |
| Span-based audio fetch | Not previously documented | [[Span-Based Audio Fetch|Hot-Path-Audio-Span-Based-Fetch]] | Research candidate | Crossing SGE/loop/MMIO boundaries |
| Prepared vertex layout | Partial adjacency only: bounded uploads optimize bytes, not layout rebuilding | [[Prepared Vertex Layouts|Hot-Path-Vulkan-Prepared-Vertex-Layout]] | Research candidate | Stale structural key or live address |
| Surface coverage index | Overlap checks were protected invariants, but no index page existed | [[Surface Coverage Index|Hot-Path-Vulkan-Surface-Coverage-Index]] | Research candidate | False-negative overlap proof |
| ADPCM decoded-block reuse | Not previously documented | [[ADPCM Block Reuse|Hot-Path-Audio-ADPCM-Block-Reuse]] | Research candidate | In-place guest-memory mutation |
| Mono resampling | Not previously documented | [[Mono Resampling|Hot-Path-Audio-Mono-Resampling]] | Research/HOLD candidate | Persistent phase/history transitions |
| Uniform dirty summaries/copy plans | Partial adjacency: unchanged-shader shortcut does not optimize partial uniform execution | [[Uniform Update Plans|Hot-Path-Vulkan-Uniform-Update-Plans]] | Research candidate | Missed dirty writer or stale layout |
| Precompiled fixed internal shaders | Partial adjacency: persistent cache handles learned dynamic source, not build-known GLSL | [[Precompiled Internal Shaders|Hot-Path-Vulkan-Precompiled-Internal-Shaders]] | Research candidate | Target/policy artifact mismatch |
| PFIFO constant status read | Not covered by changing-register fence fast path | [[PFIFO Constant Status Read|Hot-Path-PFIFO-Constant-Status-Read]] | Low-priority measurement candidate | Treating a model constant as hardware truth |

### Common design rule

```mermaid
flowchart LR
    A[Identify complete dependency key] --> B[Prepare result or execution plan]
    B --> C[Cheap validity check at use]
    C -->|Valid| D[Reuse prepared work]
    C -->|Invalid| E[Run maintained reference preparation]
    E --> F[Publish new prepared state]
    D --> G[Same guest-visible result]
    F --> G
```

These candidates are not automatically user-facing Advanced settings. Exact tables or build-time artifacts may become unconditional after exhaustive proof. Stateful caches, address-span routes and ownership changes should begin behind diagnostic/test controls until correctness and value are established.

### Audit items not promoted to dedicated shortcuts

- **Reordering guest draws or voice mixing:** dependency/order semantics make this a different correctness project, not prepared metadata reuse.
- **Replacing sinc resampling with linear interpolation:** the source comment is not evidence of numerical or quality equivalence; mono channel specialization is documented separately.
- **Indexed render-pass lookup:** plausible, but the current key space and lookup count must be measured before replacing a short linear search with larger infrastructure.
- **Broad constant-MMIO bypass:** rejected. Only the exact current-model `NV_PFIFO_RUNOUT_STATUS` case received a measurement page.
<!-- PREPARED_WORK_CANDIDATES_END -->

