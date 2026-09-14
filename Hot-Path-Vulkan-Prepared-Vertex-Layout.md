# Prepared Vulkan Vertex Layouts

<!-- PERFORMANCE_CLASSIFICATION_START -->
> **Mechanism class:** Prepared-state optimization — not a shortcut
>
> **Why:** Layout-dependent descriptions and conversion choices are retained while addresses, ranges, freshness and provoking values remain per draw.
>
> **General/reference route:** Reconstruct structural attribute metadata on each bind.
>
> **Validity basis:** Complete layout key, renderer/device capabilities, state-change invalidation, and strict separation from live vertex data.
>
> **Safety note:** Dependency completeness determines validity; no per-draw memory/coherency check may be skipped.
<!-- PERFORMANCE_CLASSIFICATION_END -->


> **Status:** Source-backed structural-plan candidate; not implemented and not benchmarked.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Scope:** Repeated vertex-attribute classification and Vulkan description construction in `pgraph_vk_bind_vertex_attributes()`.

This candidate separates vertex **layout** work from vertex **data** work. Current binding rebuilds structural information each invocation even when attribute formats, counts, strides and enabled/uniform classification remain unchanged.

It is different from [[Bounded Vertex Uploads|Hot-Path-Vulkan-Bounded-Vertex-Uploads]]. Bounded uploads reduce how much vertex data is copied. A prepared layout avoids reconstructing how that data will be interpreted.

## Why this is applicable

Current code resets masks and active-description counts, walks all NV2A attribute slots, classifies formats, selects Vulkan formats, determines conversion/swizzle requirements, resolves binding locations, and builds `VkVertexInputBindingDescription` and `VkVertexInputAttributeDescription` arrays.

The same function also performs draw-dependent operations:

- resolves current DMA-backed source addresses;
- computes ranges from the draw's minimum/maximum element;
- schedules memory freshness/upload work;
- reads the provoking vertex to update inline values;
- handles inline-array versus DMA-backed data.

These groups have different dependencies and should not automatically have the same rebuild lifetime.

## Why it may help

Potentially avoided work includes:

- scanning disabled/uniform attributes;
- repeated format switch/classification;
- repeated Vulkan format lookup;
- rebuilding binding and attribute descriptions;
- recomputing conversion and swizzle masks;
- repeatedly assigning structural binding locations;
- resolving the same pair of DMA descriptors once per attribute instead of once per binding operation.

The benefit depends on layout stability:

```text
potential
    = vertex-bind calls
    - prepared-layout rebuilds
```

If guest software changes layout almost every draw, a persistent plan may not pay for itself.

## Current flow

```mermaid
flowchart TD
    A[Bind vertex attributes for draw] --> B[Reset structural masks and counts]
    B --> C[Iterate every NV2A attribute slot]
    C --> D[Classify enabled/uniform and format]
    D --> E[Select VkFormat and conversion/swizzle behavior]
    E --> F[Resolve DMA address and draw range]
    F --> G[Update provoking/inline value]
    G --> H[Build binding and attribute descriptions]
    H --> I[Schedule required memory freshness/upload]
    I --> J{More attributes?}
    J -->|Yes| C
    J -->|No| K[Use constructed vertex input state]
```

## Candidate flow

```mermaid
flowchart TD
    A[Vertex layout-affecting state] --> B[Build layout key]
    B --> C{Prepared layout hit?}
    C -->|No| D[Classify active/uniform attributes]
    D --> E[Build formats, binding locations and conversion masks]
    E --> F[Publish PreparedVertexLayout]
    C -->|Yes| G[Reuse prepared structural plan]
    F --> G
    G --> H[Resolve current DMA descriptors/addresses]
    H --> I[Apply draw range and freshness/coherency checks]
    I --> J[Update provoking/inline values]
    J --> K[Bind using prepared descriptions plus live offsets]
```

## Proposed plan contents

A `PreparedVertexLayout` may contain:

- active attribute indices in processing order;
- uniform attribute mask;
- compressed/conversion mask;
- D3D swizzle mask;
- `VkFormat` for each active attribute;
- stable attribute-to-binding-location mapping;
- binding/attribute description templates;
- format-specific copy/conversion kernel identifiers;
- which of the two vertex DMA objects each attribute uses.

It must not contain stale draw-specific values:

- mapped host pointers or guest addresses without a proven lifetime;
- minimum/maximum element range;
- current dirty/freshness state;
- current inline/provoking values;
- pending surface readback result;
- command-buffer ownership/lifetime data.

## Layout key and invalidation

The key must cover every field that changes structural interpretation, including:

- attribute enabled/count state;
- format/type/count;
- stride where it appears in Vulkan binding descriptions;
- inline versus DMA-backed mode and inline stride;
- conversion/swizzle requirements;
- any renderer capability or fallback that changes selected format;
- shader-visible location contract if it can change.

DMA base addresses should normally remain live draw data. A narrower per-call optimization can map vertex DMA A and B once each and reuse those results for attributes selecting the same descriptor.

## Seen in the wild

**Direct graphics-API precedent:** Vulkan expresses vertex input through prepared binding and attribute descriptions, usually incorporated into a pipeline or dynamic vertex-input state. Engines commonly derive a reusable layout object from mesh/format declarations and combine it with live buffers and offsets at draw time.

The NV2A-specific complication is that inline values, conversion, DMA descriptors and guest memory coherency remain dynamic and cannot be frozen into a host-engine-style mesh layout blindly.

## Code and ownership map

| Area | Role |
| --- | --- |
| `vk/vertex.c::pgraph_vk_bind_vertex_attributes()` | Current mixed structural/live processing |
| `PGRAPHState::vertex_attributes[]` | Guest-derived attribute descriptions and inline values |
| `PGRAPHVkState` description arrays/masks | Current output of layout preparation |
| `nv_dma_map()` | Live source mapping for vertex DMA A/B |
| Render/PFIFO thread | Owns plan use, state changes and coherency scheduling |

## Evidence and counters

```text
vertex_bind_calls
vertex_layout_key_checks
vertex_layout_plan_hits
vertex_layout_plan_rebuilds
active_attributes_processed
attribute_slots_scanned
vertex_dma_map_calls
prepared_layout_cpu_ns
live_vertex_bind_cpu_ns
```

Useful ratios:

```text
plan hit ratio
slots scanned per active attribute
DMA maps per bind
```

Expected successful signature:

```text
stable-layout draw sequence
    -> one plan rebuild
    -> many plan hits
    -> live address/range/coherency work unchanged
    -> lower draw-preparation CPU
```

## Risks

- Omitting a layout-affecting state bit from the key.
- Caching guest/host pointers across DMA remap or snapshot restore.
- Treating stride as live when it changes Vulkan structural state, or structural when a dynamic path can safely handle it.
- Reusing descriptions across inline and DMA-backed paths incorrectly.
- Stale provoking-vertex or inline-value state.
- Hiding required surface readback or dirty-memory checks inside the plan.
- Cache lookup/hash cost exceeding reconstruction cost for highly dynamic layouts.
- Growing pipeline/layout combinations and shifting work downstream rather than removing it.

## Qualification

1. Split current code into pure structural preparation and live bind helpers without changing behavior.
2. Differentially compare generated masks/descriptions for existing unit/XISO layouts.
3. Test every supported attribute format/count/stride and inline mode.
4. Test layout changes one field at a time and prove rebuilds.
5. Test DMA base/remap changes without layout changes and prove live address refresh.
6. Test provoking values, stride-zero uniform attributes and conversion/swizzle routes.
7. Test surface overlap/readback, dirty pages, snapshots and renderer teardown.
8. Measure plan hit ratio before claiming value.
9. Compare Release CPU profiles, frame tails and pipeline-cache behavior.

## Disposition

**Applicable and potentially broad, but only if layout stability is measured.** Start by splitting structural and live work and adding counters; do not begin with a complex global hash cache.

## Related pages

- [[Hot-Path Shortcuts|Hot-Path-Shortcuts]]
- [[Bounded Vertex Uploads|Hot-Path-Vulkan-Bounded-Vertex-Uploads]]
- [[Surface Coverage Index|Hot-Path-Vulkan-Surface-Coverage-Index]]
- [[Vulkan Renderer|Vulkan-Renderer]]
- [[Vertex Uploads & Render-Pass Lifetime|Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]]
