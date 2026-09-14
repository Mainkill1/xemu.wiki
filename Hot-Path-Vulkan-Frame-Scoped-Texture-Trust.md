# Vulkan Frame-Scoped Texture Trust

<!-- PERFORMANCE_LIFECYCLE_START -->
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Approximate shortcut  
> **State:** Source-backed; runtime value is not established.
<!-- PERFORMANCE_LIFECYCLE_END -->


> **Status:** Applicable approximation candidate; not implemented, not benchmarked, and unsuitable as an unlabeled default.
>
> **Mechanism class:** Assumption-based shortcut / deferred validation.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Backend:** Vulkan.

## Summary

Current Vulkan texture validation can test and clear guest-memory dirty pages, propagate `possibly_dirty` state through active texture-cache entries, inspect surface overlap, hash content, and upload changed data. The proposed shortcut validates an admitted RAM-backed texture once at a defined guest-frame boundary, then bypasses repeated validation for later uses in the same frame.

This is **not equivalent behavior** when the guest rewrites texture or palette memory after the first validation and samples it again before the next boundary. The proposal is useful only as an explicit compatibility/performance approximation with a measured stale-content window.

## What would disappear

On an admitted same-frame hit, xemu would bypass:

- dirty-page test-and-clear work;
- propagation through active cache entries;
- surface-overlap searches;
- content hashing triggered by possible dirtiness;
- upload/rebind work that the skipped validation might otherwise request.

The shortcut must not clear dirty evidence merely because it chose not to inspect it.

## Current flow

```mermaid
flowchart TD
    A[Texture stage used] --> B[Resolve source, palette and current binding]
    B --> C{Binding/state already potentially reusable?}
    C -->|No| R[Run normal create/update path]
    C -->|Yes| D[Test and clear texture/palette dirty pages]
    D --> E[Propagate possibly-dirty state to overlapping cached entries]
    E --> F{Surface overlap, source change or content change?}
    F -->|Yes| R
    F -->|No| G[Retain validated binding]
    R --> H[Hash/upload/copy/bind as required]
    G --> I[Draw]
    H --> I
```

`check_texture_possibly_dirty()` is not a pure predicate: it consumes dirty-memory evidence and can mark multiple cache entries. That side effect is part of the reference semantics and makes careless A/B instrumentation invalid.

## Candidate flow

```mermaid
flowchart TD
    A[Texture stage used] --> B{Narrow texture class admitted?}
    B -->|No| R[Run maintained reference validation]
    B -->|Yes| C{Binding version and trusted frame match?}
    C -->|No| R
    C -->|Yes| D{Policy permits frame trust?}
    D -->|No| R
    D -->|Yes| E[Retain existing binding without memory validation]
    R --> F{Reference validation succeeds?}
    F -->|Yes| G[Publish trusted frame and binding version]
    F -->|No| H[Preserve retry/dirty state]
    E --> I[Draw with possibly stale contents]
    G --> I
```

## Initial admission should be deliberately narrow

A first experiment should admit only textures that are:

- RAM-backed rather than surface-sourced;
- non-paletted;
- represented by an existing complete binding;
- using the same effective texture state and DMA address;
- not known `possibly_dirty` at the first validation;
- not overlapping a current or retained render surface;
- not crossing a snapshot restore, renderer reset, or resource recreation;
- not shared through another binding whose writes require independent invalidation.

Palette textures, surface aliases, dynamic DMA remaps, and same-address resource reuse should begin on the reference route. Expanding the admitted subset is a later experiment.

## Frame boundary is part of the approximation

A “guest frame” must be defined precisely. A display-write or `pg->frame_time` transition may be a useful serial, but neither automatically proves that the title treats all texture writes within that interval as deferred to the next frame.

The required contract is not merely “refresh eventually.” It must state:

- which event expires trust;
- whether dirty evidence remains pending;
- the maximum intended stale interval;
- what happens when no normal frame boundary occurs;
- how pause, snapshot, reset, and skipped presentation affect the serial.

## Decisive stale-content fixture

```text
1. Upload red texture bytes.
2. Draw the texture and complete reference validation.
3. Overwrite the same guest bytes with blue without rebinding.
4. Draw again before the trust boundary expires.
5. Advance the defined boundary.
6. Draw again.
```

The exact route establishes when blue becomes visible. The approximate route is expected to expose its difference at step 4 and must recover at the documented boundary. If blue never appears, dirty evidence or trust invalidation has been lost.

Repeat the fixture with:

- palette-only writes;
- a second binding sharing the same memory;
- texture DMA descriptor remapping;
- GPU-written surface content;
- same-address resource destruction/recreation;
- snapshot restore without advancing the serial.

## Emulation boundary

The physical NV2A can observe memory changes according to its own fetch/cache behavior. Current xemu uses guest-memory dirty tracking, hashes, host images, and explicit surface aliases to approximate that behavior.

This shortcut does not claim improved hardware accuracy. It deliberately trades same-frame texture freshness for less host validation work.

## Why it may help

The opportunity is:

```text
repeated uses after first validation
× cost of dirty-page checks, cache propagation, overlap scans and hashes
− trust/version bookkeeping
```

It is worth continuing only if counters show frequent repeated validation of unchanged admitted bindings and meaningful renderer CPU time in the removed work.

## Seen in xemu

The expensive operations and side effects are source-confirmed. No current benchmark proves that repeated same-frame validation is a material bottleneck or that affected titles tolerate delayed visibility.

The existing [[Clean Texture Stages|Hot-Path-Vulkan-Clean-Texture-Stages]] shortcut is exact under its guards and should not be confused with this proposal. Clean-stage skipping still consults the relevant current validation state; frame trust intentionally stops consulting memory after the first admitted validation.

## External precedent

Frame-scoped resource validity is common in engines that own all resource mutations. That precedent is weaker for an emulator because guest software can modify memory through paths the host renderer does not directly own. Therefore this must remain an approximation unless all same-frame mutation sources become tracked.

## Counters

```text
texture_validation_requests
frame_trust_opportunities
frame_trust_hits
frame_trust_reference_calls
frame_trust_reject_surface
frame_trust_reject_palette
frame_trust_reject_dma_change
frame_trust_reject_possible_dirty
memory_dirty_tests
cache_entries_visited
bytes_hashed
upload_bytes
stale_oracle_differences
frames_until_refresh
renderer_cpu_ns
```

## Risks

- Persistent stale content because dirty evidence was consumed or lost.
- A frame serial that does not match the title’s resource lifetime.
- Palette or alias writes escaping the binding version.
- DMA remap without texture-state write.
- Snapshot restore preserving stale trust stamps.
- GPU-produced contents changing without a RAM dirty event.
- Local CPU savings offset by later upload bursts or additional rendering errors.
- A compatibility option being mislabeled as an exact optimization.

## Qualification

1. Implement the stale-content fixture and recovery oracle first.
2. Keep reference and candidate fixtures independently seeded; reference validation mutates dirty state.
3. Add per-reason admission counters without per-draw text logging.
4. Run texture, palette, alias, DMA-remap, reset, restore, eviction, and teardown tests.
5. Run Vulkan validation and full XISO correctness coverage.
6. Use texture-heavy representative titles and compare renderer CPU, frame p95/p99, uploads, hashes, and visual differences.
7. Define a title or compatibility scope before any product exposure.
8. Reject the shortcut if the stale interval is not bounded and recoverable.

## Disposition

**Applicable only as an explicitly approximate, opt-in research shortcut.** It must never be described as equivalent merely because most tested frames appear unchanged.

## Related pages

- [[Clean Texture Stages|Hot-Path-Vulkan-Clean-Texture-Stages]]
- [[Vulkan Texture Image and Sampler Separation|Hot-Path-Vulkan-Texture-Image-Sampler-Separation]]
- [[Assumption-Based Shortcut Validation|Assumption-Based-Shortcut-Validation]]
- [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]]
