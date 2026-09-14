# Vulkan Shader Selection Epoch Trust

<!-- PERFORMANCE_LIFECYCLE_START -->
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Assumption shortcut  
> **State:** Source-backed; runtime value is not established.
<!-- PERFORMANCE_LIFECYCLE_END -->


> **Status:** Applicable extension of an existing shortcut; not implemented as a generation-only route and not benchmarked.
>
> **Mechanism class:** Guarded shortcut / dependency-generation trust.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Backend:** Vulkan.

## Summary

Current xemu already has [[Skip Unchanged Shader Work|Hot-Path-Vulkan-Unchanged-Shader-Work]]. That shortcut retains the current executable only after checking several current-state conditions: no register writes since the draw, no dirty program data, a complete current binding and pipeline, unchanged hybrid selection epoch, unchanged non-register shader state, and no dirty pipeline state.

This proposal is a stronger variant. It asks whether all shader-selection dependencies can be represented by one renderer-owned generation so a common hit performs one generation comparison instead of repeating the dirty-register scans and state comparisons.

It is **not** a separate implemented shortcut today. It belongs as a research extension because the current conservative route is already the maintained baseline.

## What would disappear

On a trusted generation hit, the draw would bypass:

- the fixed dirty-register list scan;
- per-combiner-stage dirty-register checks;
- texture-register dirty checks;
- repeated non-register state comparison;
- construction and zeroing of a complete `ShaderState`;
- route/key work already proven unchanged by the generation.

Dynamic uniforms, descriptors, textures, draw resources, and ubershader controls remain live. This shortcut concerns **selection of the executable**, not all draw preparation.

## Current source flow

`pgraph_glsl_check_shader_state_dirty()` checks `program_data_dirty`, a fixed register list, active combiner-stage registers, non-register inputs, and texture registers. `pgraph_glsl_get_shader_state()` then clears `program_data_dirty`, zeroes a complete `ShaderState`, and repopulates vertex, geometry, and fragment state.

The existing Vulkan shortcut avoids much of that work only after several direct guards remain favorable.

```mermaid
flowchart TD
    A[Draw needs shader binding] --> B{Current fast-path control enabled?}
    B -->|No| R[Run full state and route preparation]
    B -->|Yes| C{No register/program change?}
    C -->|No| R
    C -->|Yes| D{Binding and complete pipeline valid?}
    D -->|No| R
    D -->|Yes| E{Selection epoch, non-register state and pipeline unchanged?}
    E -->|No| R
    E -->|Yes| F[Retain current executable]
    F --> G[Refresh dynamic uniforms, controls and resources]
    R --> G
```

## Candidate flow

```mermaid
flowchart TD
    A[Shader-affecting state writer] --> B[Increment shader-selection generation]
    C[Hybrid result publication or cache replacement] --> B
    D[Reset, restore or renderer recreation] --> E[Invalidate retained selection]
    B --> E

    F[Draw needs shader binding] --> G{Retained selection valid and generation equal?}
    G -->|Yes| H[Retain complete executable without rescanning dependencies]
    G -->|No| I[Run maintained reference selection]
    I --> J[Publish retained selection and current generation]
    H --> K[Update dynamic uniforms, controls, textures and draw resources]
    J --> K
```

## Required generation sources

The generation must change for every dependency that can change the effective shader or graphics pipeline route, including at least:

- vertex-program data and execution mode;
- combiner controls and active-stage inputs/outputs;
- relevant texture format/filter/control state;
- primitive mode and polygon/geometry behavior;
- active/uniform/compressed/swizzled attribute classification;
- texture-matrix enable state;
- surface scale and relevant color/zeta format state;
- ubershader versus specialized route selection;
- publication of a newly complete specialized pipeline;
- cache eviction or replacement of the retained executable;
- renderer reset, snapshot restoration, and recreation.

A write-path-only implementation is unsafe if any dependency can change through direct state mutation, restoration, or worker publication without using that writer.

## Emulation boundary

The Xbox guest observes the shader behavior and draw ordering. It does not observe whether xemu rescanned dirty arrays or compared one generation.

The exact acceptance contract is:

> Equal generation means the same complete executable would be selected by the maintained reference route for this draw.

That contract is stronger than “no commonly observed register changed.” It requires complete dependency coverage.

## Code and ownership map

| Area | Role |
| --- | --- |
| `hw/xbox/nv2a/pgraph/glsl/shaders.c` | Current state reconstruction and dirty inspection |
| `hw/xbox/nv2a/pgraph/vk/draw.c` | Existing conservative shortcut and route activation |
| PGRAPH register/state writers | Candidate generation increments |
| Hybrid compiler/pipeline publication | Generation change when a better complete route becomes ready |
| Renderer reset/load/recreation | Retained-selection invalidation |
| Renderer thread | Sole owner of retained executable selection |

## Why it may help

The opportunity depends on:

```text
shader-binding requests
× percentage with unchanged selection
× cost of current repeated checks/reconstruction
− cost moved into state writers
```

This is worthwhile only if selection requests greatly outnumber shader-affecting state changes and the current checks appear in Release profiles or bounded timers.

## Seen in xemu

The need is source-backed, and current main already contains a conservative unchanged-shader shortcut. That demonstrates a real common-case target, but it does **not** prove that replacing all its guards with one generation is faster or complete.

No current evidence establishes the cost of the remaining checks relative to uniforms, textures, descriptor work, or pipeline handling.

## External precedent

Generation counters and versioned prepared state are common renderer patterns. They are useful when one owner can enumerate all mutations. That general precedent does not prove xemu’s dependency set; guest register state, direct state changes, snapshots, and asynchronous hybrid publication make the invalidation proof emulator-specific.

## Counters

```text
shader_selection_requests
existing_conservative_hits
reference_selection_calls
generation_hits
generation_misses
generation_invalidations_by_reason
reference_comparisons_in_correctness_mode
selection_mismatches
writer_increment_cpu_ns
selection_cpu_ns
```

A diagnostic correctness build should occasionally run an independently seeded reference selection and compare the selected route/key without mutating the candidate’s live dirty state.

## Negative controls

1. Omit one register-writer increment and prove a single-dependency test detects stale selection.
2. Publish a hybrid pipeline without incrementing the generation and prove route promotion is missed.
3. Restore a snapshot with the same numeric generation but different shader state; the retained selection must be invalidated independently.
4. Recreate or evict the active pipeline while preserving guest state; the retained handle must not remain trusted.
5. Change one non-register dependency at a time, including attribute classification and surface scale.

## Risks

- Missing an obscure dependency writer.
- Treating a guest register epoch as sufficient when host resource readiness also changes selection.
- Generation wrap without invalidation strategy.
- Reset/load restoring a stale retained generation.
- Extra writer bookkeeping costing more than the checks it replaces.
- Hiding a current invalidation bug by moving it behind one trusted number.

## Qualification

1. Add complete mutation inventory and unit tests for every dependency family.
2. Add deliberate broken-writer negative controls.
3. Compare generation selection against an independently owned reference state.
4. Run Vulkan XISO with output/hash and validation checks.
5. Exercise PGR2 and Morrowind with route counters and Release profiling.
6. Verify snapshot restore, renderer recreation, worker completion, cache eviction, and teardown.
7. Report local selection work and whole-frame p95/p99; a faster local check without frame benefit remains diagnostic only.

## Disposition

**Applicable, but not a new current shortcut.** The current conservative shortcut should remain the reference until a complete generation contract and a measured benefit are proven.

## Related pages

- [[Skip Unchanged Shader Work|Hot-Path-Vulkan-Unchanged-Shader-Work]]
- [[Vulkan Hybrid Ubershader|Hot-Path-Vulkan-Hybrid-Ubershader]]
- [[Assumption-Based Shortcut Validation|Assumption-Based-Shortcut-Validation]]
- [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]]
