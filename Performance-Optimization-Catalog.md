# Performance Optimization Catalog

> **Purpose:** Classify xemu performance work by the mechanism it changes. This page is broader than [[Hot-Path Shortcuts|Hot-Path-Shortcuts]].
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`

The previous Wiki hierarchy used **shortcut** as a catch-all for anything that made a hot path cheaper. That was too broad.

A toggle, an optimized implementation, or a measurable speedup does **not** automatically make a feature a shortcut.

## The classification rule

A **shortcut** exists when xemu keeps a more general route that is already correct, then skips or bypasses part of that route because a narrower condition says the omitted work is unnecessary or replaceable.

Typical shortcut shape:

```mermaid
flowchart TD
    A[Guest or host operation] --> B[Cheap guard, assumption or special-case test]
    B -->|Not proven safe| R[General maintained route]
    B -->|Narrow case accepted| S[Bypass or shortened route]
    R --> Z[Required guest-visible result]
    S --> Z
```

A useful shortcut normally has all of these properties:

1. A complete reference route remains available.
2. The optimized route bypasses validation, reconstruction, synchronization, conversion, dispatch or another operation performed by that reference route.
3. A cheap guard, constant, threshold, capability test or state key selects the bypass.
4. A wrong guard or stale assumption can create a correctness, ordering or lifetime failure.
5. The reference route can still be forced for diagnosis.

An **unprotected shortcut** is not a production fast path. It is a research/HOLD path until its assumption and fallback are explicit.

## Mechanism classes

| Class | Definition | Typical proof |
| --- | --- | --- |
| **Guarded shortcut / bypass** | Skips part of a maintained general route under a narrow condition | Prove the guard, force both routes, compare results |
| **Cache or prepared work** | Reuses an exact result after validating all dependencies | Prove key completeness, invalidation and lifetime |
| **Structural optimization** | Rewrites the normal algorithm so it performs less unnecessary work | Prove equivalent ranges, order and output |
| **Resource-management policy** | Changes allocation, capacity, lifetime or reclamation strategy | Prove ownership, rollover, failure and resource bounds |
| **Alternate execution / fallback** | Uses another complete implementation of the same guest semantics | Differential semantic and lifecycle testing |
| **Heuristic / tuning policy** | Selects sizes, thresholds or concurrency from measured assumptions | Sensitivity sweep and safe fallback |
| **Diagnostic reference mode** | Intentionally chooses a slower/general route to isolate a mechanism | Same-binary reachability and identity evidence |

These classes can overlap. For example, the Windows short-wait route is a guarded bypass selected by a heuristic threshold. Vulkan transient-buffer growth is a resource-management policy with tuned initial sizes; it is **not** a shortcut merely because it contains size constants.

## Important distinction: toggle versus mechanism

An Advanced-menu control exists so an implementation can be isolated. It does not define what the implementation is.

```text
Toggle present
    != shortcut

Reference mode present
    != shortcut

Magic number present
    != shortcut
```

The mechanism is classified by **what code is avoided or reorganized**, not by whether the UI can turn it off.

## Current catalog

### Guarded shortcuts and bypasses

| Page | Bypassed work | Selection basis | Status |
| --- | --- | --- | --- |
| [[Bulk Packet Processing|Hot-Path-PGRAPH-Bulk-Packet-Processing]] | Scalar per-word method dispatch | Packet type, complete preflight and mode | Implemented |
| [[Fast Fence Polling|Hot-Path-PGRAPH-Fast-Fence-Polling]] | Coarse PGRAPH lock on one exact register read | Exact address, exact 32-bit width and ordered writer | Implemented |
| [[Skip Unchanged Shader Work|Hot-Path-Vulkan-Unchanged-Shader-Work]] | Repeated shader route/key/pipeline preparation | Complete unchanged-state proof | Implemented |
| [[Color-Download Folding|Hot-Path-Vulkan-Color-Download-Folding]] | Separate download submission/wait | Producer command buffer and eligible color path | Implemented |
| [[Clean Texture Stages|Hot-Path-Vulkan-Clean-Texture-Stages]] | Per-stage rebuild/bind inside an already-entered slow bind | Dirty, overlap, source and DMA-address guards | Implemented path; planned control |
| [[Unchanged Scanout|Hot-Path-Vulkan-Unchanged-Scanout]] | Fresh `render_display()` work | Full completed-output reuse key | Implemented path; planned control |
| [[Windows Short Waits|Hot-Path-Windows-Short-Waits]] | Short busy-spin reference route | Windows, timeout range, policy and timer availability | Implemented; heuristic threshold |
| [[Windows QPC Conversion|Hot-Path-Windows-QPC-Conversion]] | Generic `muldiv64()` conversion | Exact divisibility established at startup | Implemented; planned diagnostic control |
| [[Native S3TC Upload|Hot-Path-OpenGL-Native-S3TC]] | CPU decompression and uncompressed upload | Format/layout/capability eligibility | Implemented |
| [[PFIFO Constant Status Read|Hot-Path-PFIFO-Constant-Status-Read]] | PFIFO mutex and general register switch | One exact register whose current model returns a constant | Candidate; assumption-based |

### Caches and prepared work

| Page | Reused/prepared result | Why it is not primarily a shortcut |
| --- | --- | --- |
| [[Shader Caching|Hot-Path-Vulkan-Shader-Caching]] | Exact generated-source SPIR-V and process-local objects | Validates a cache key rather than bypassing an otherwise-required semantic check |
| [[Texture Image/Sampler Separation|Hot-Path-Vulkan-Texture-Image-Sampler-Separation]] | Independently owned image and sampler resources | Changes cache identity and object ownership structure |
| [[Audio Attenuation Lookup|Hot-Path-Audio-Attenuation-Lookup]] | Exact finite-domain attenuation result | Precomputes the same calculation for every possible input |
| [[Prepared Voice Controls|Hot-Path-Audio-Prepared-Voice-Control]] | Decoded routing, gain and filter inputs | Reuses prepared metadata after comparing fresh guest control words |
| [[ADPCM Block Reuse|Hot-Path-Audio-ADPCM-Block-Reuse]] | Decoded compressed block | Content-keyed cache across callbacks |
| [[Prepared Vertex Layout|Hot-Path-Vulkan-Prepared-Vertex-Layout]] | Structural attribute descriptions and conversion choices | Separates layout lifetime from per-draw data lifetime |
| [[Surface Coverage Index|Hot-Path-Vulkan-Surface-Coverage-Index]] | Search metadata and negative overlap proof | Replaces repeated list scans with maintained coverage metadata |
| [[Uniform Update Plans|Hot-Path-Vulkan-Uniform-Update-Plans]] | Dirty summaries and copy plans | Maintains derived metadata instead of early-returning past required updates |
| [[Precompiled Internal Shaders|Hot-Path-Vulkan-Precompiled-Internal-Shaders]] | Build-known SPIR-V artifacts | Moves fixed compilation work to the build rather than bypassing runtime correctness |

### Structural and resource-management optimizations

| Page | Normal algorithm change | Classification |
| --- | --- | --- |
| [[Bounded Vertex Uploads|Hot-Path-Vulkan-Bounded-Vertex-Uploads]] | Copy only the draw-required vertex range | Structural data-movement optimization |
| [[Transient-Buffer Growth|Hot-Path-Vulkan-Transient-Buffer-Growth]] | Allocate/grow storage from observed demand instead of relying on oversized or prematurely drained storage | Resource-management policy |
| [[Span-Based Audio Fetch|Hot-Path-Audio-Span-Based-Fetch]] | Resolve an address span and format kernel once, then process that span | Loop and memory-access restructuring |

### Alternate execution and specialization

| Page | Alternate implementation | Classification |
| --- | --- | --- |
| [[Hybrid Ubershader|Hot-Path-Vulkan-Hybrid-Ubershader]] | General fallback fragment-combiner execution while exact specialization is built | Alternate execution/fallback strategy |
| [[Mono Voice Resampling|Hot-Path-Audio-Mono-Resampling]] | One-channel resampling for a proven mono voice | Specialized execution candidate; not yet a qualified shortcut |

## Why transient-buffer growth is not a shortcut

Vulkan transient-buffer growth does not say:

> “This expensive correctness work probably does not matter; skip it.”

It says:

> “Represent the required storage with a better allocation/lifetime policy.”

The implementation may still have a slower reference policy for A/B testing, and it may contain tuned constants such as an initial capacity. Those facts make it controllable and heuristic in places, but they do not turn the mechanism into a bypass.

A useful test is:

```text
Does the candidate skip a general correctness path because a narrow condition says it can?
    yes -> likely shortcut
    no  -> classify the actual mechanism instead
```

For transient-buffer growth, the answer is **no**. It changes capacity management while retaining all command-buffer ownership and allocation safety requirements.

## Safety grading for real shortcuts

Shortcut pages should identify one of these grades:

| Grade | Meaning |
| --- | --- |
| **Guarded and maintained** | Every invariant is explicit and the reference route remains tested |
| **Capability-dependent** | Correct only when a host/API feature contract is present |
| **Heuristic with fallback** | Uses a threshold or tuning constant but falls back safely |
| **Current-model assumption** | Preserves an xemu behavior that may not describe complete hardware behavior |
| **Research/HOLD** | A bypass exists before its guard, invalidation or fallback is proven |

No default production route should be described as safe merely because an edge case is believed to be rare.

## Documentation rule

Every mechanism page must state:

```text
Mechanism class
Work avoided or reorganized
General/reference route, if one exists
Selection guard or dependency key
What happens when the proof fails
Whether constants are semantic, capability-derived or heuristic
Failure if the assumption is wrong
```

Use [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]] only for true bypass/fast-path experiments. Use [[Using Performance Controls|Using-Performance-Controls]] and [[Performance Methodology|Performance-Methodology]] for caches, structural optimizations, resource policies and alternate execution strategies.

<!-- ASSUMPTION_SHORTCUT_XLINK_START -->
## Validated assumption-based shortcuts

Use [[Assumption-Based Shortcut Validation|Assumption-Based-Shortcut-Validation]] for the source audit of seven proposed real bypasses. The page records which ideas are exact, approximate, already substantially implemented, conditionally applicable, or not yet specific enough to promote from architecture research.
<!-- ASSUMPTION_SHORTCUT_XLINK_END -->

## Related pages

- [[Hot-Path Shortcuts|Hot-Path-Shortcuts]]
- [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]]
- [[Using Performance Controls|Using-Performance-Controls]]
- [[Performance Methodology|Performance-Methodology]]
- [[Pull Request Lessons|Pull-Request-Lessons]]

<!-- VCPU_SHORTCUT_XLINK_START -->
## vCPU translator and backend candidates

[[vCPU Shortcut Candidates|vCPU-Shortcut-Candidates]] validates the current fork at `322986f4c5502b3fa887a9605ac8cd88e9b2c579` and classifies each proposal before recommending testing.

| Mechanism | Classification |
| --- | --- |
| [[Native Reciprocal Estimates|Hot-Path-vCPU-Native-Reciprocal-Estimates]] | Approximate host-ISA/helper shortcut |
| [[Helper-Aware x87 Cache Retention|Hot-Path-vCPU-Helper-Aware-x87-Cache-Retention]] | Exact guarded state-materialization shortcut |
| [[Native SSE Arithmetic|Hot-Path-vCPU-Native-SSE-Arithmetic]] | Host-ISA/helper shortcut; exactness depends on FP policy |
| [[FP Control-State Retention|Hot-Path-vCPU-FP-Control-State-Retention]] | Exact guarded control-state shortcut |
| [[REP MOVS RAM Chunks|Hot-Path-vCPU-REP-MOVS-RAM-Chunks]] | Exact guarded bulk-memory shortcut for admitted spans |
| [[Windows XMM Register Budget|vCPU-Windows-XMM-Register-Budget]] | Register-allocation/JIT-boundary optimization, not a shortcut |
| [[x87 Comparison Flag Capture|vCPU-x87-Comparison-Flag-Capture]] | Instruction-selection optimization, not a shortcut |
<!-- VCPU_SHORTCUT_XLINK_END -->
