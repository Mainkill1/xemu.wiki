# PR #15 — ENG-2026-523: Fix Vulkan bordered cubemap mip copy extents

[PR #15](https://github.com/Mainkill1/xemu/pull/15)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `cb89434e45a5191eda85abba25812192fe1c9b21` (`fix/eng-2026-523-cumulative-s-vulkan-bordered-cubemap-copy-ueda1ccde`)
- **Reviewed head:** `cb89434e45a5191eda85abba25812192fe1c9b21`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `fix/eng-2026-523-cumulative-s-native-gl-s3tc-border-mips-u393db700` at `a1645a8612b6222437e2da17915258412a9beee0`
- **Subsystem:** Vulkan texture / layout

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-523: Fix Vulkan bordered cubemap mip copy extents
- **Why it was attempted:** Observed problem: A stored bordered payload can exceed the logical Vulkan mip extent and produce an invalid copy extent. Profiling evidence: N/A — no matched current-main profile exists; historical records remain below. Suspected cause: Stored bordered dimensions were passed as copy extents instead of preserving stored addressing while using logical destination bounds. Why this is worth investigating: The Vulkan command must receive a valid logical extent…
- **Current/final result:** Closed historical fix: correctness was qualified on the PR #14 stack, but current-main extraction/qualification was not established.
- **Lesson:** A bordered-cubemap mip-copy repair proven only on a historical stacked branch must be extracted and requalified on current main before it can be treated as current architecture.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/mcpx/apu/apu.c` | +19/-0 | MCPX APU worker, DSP/IRQ ownership, reset, and VMState lifecycle. |
| `hw/xbox/nv2a/debug.h` | +1/-0 | Diagnostic counters/tracing used to attribute the changed path. |
| `hw/xbox/nv2a/nv2a.c` | +2/-0 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/nv2a_int.h` | +1/-0 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/gl/renderer.h` | +1/-0 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/gl/reports.c` | +4/-1 | NV2A report/query bounds, queueing, retirement, or guest-memory publication. |
| `hw/xbox/nv2a/pgraph/gl/texture.c` | +82/-54 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/inline-elements.h` | +53/-0 | PGRAPH inline-packet capacity and atomic-mutation contract. |
| `hw/xbox/nv2a/pgraph/null/renderer.c` | +3/-1 | Renderer lifecycle, pending work, synchronization, or teardown ownership. |
| `hw/xbox/nv2a/pgraph/pgraph.c` | +164/-17 | Shared PGRAPH guest-state/method handling and renderer boundary. |
| `hw/xbox/nv2a/pgraph/pgraph.h` | +20/-1 | Shared PGRAPH state/interface declarations. |
| `hw/xbox/nv2a/pgraph/texture-layout.h` | +267/-0 | Shared texture byte-span, mip, and face-layout calculations. |
| `hw/xbox/nv2a/pgraph/texture.c` | +67/-74 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/texture.h` | +9/-28 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/buffer-size.h` | +74/-0 | Vulkan transient/staging/storage allocation and lifetime. |
| `hw/xbox/nv2a/pgraph/vk/buffer.c` | +257/-16 | Vulkan transient/staging/storage allocation and lifetime. |
| `hw/xbox/nv2a/pgraph/vk/display-reuse.h` | +74/-0 | Display-output reuse identity and invalidation contract. |
| `hw/xbox/nv2a/pgraph/vk/display.c` | +51/-16 | Display output ownership, reuse, or presentation transport. |
| `hw/xbox/nv2a/pgraph/vk/draw.c` | +182/-33 | Vulkan draw preparation/recording and the PR hot-path decision. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +35/-1 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/vk/reports.c` | +12/-2 | NV2A report/query bounds, queueing, retirement, or guest-memory publication. |
| `hw/xbox/nv2a/pgraph/vk/shaders.c` | +55/-33 | Vulkan shader binding/module caches, descriptors, hybrid routing, and publication. |
| `hw/xbox/nv2a/pgraph/vk/surface.c` | +165/-46 | Surface ownership, overlap, readback, upload, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/texture.c` | +252/-109 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/vertex-staging.h` | +131/-0 | Vertex range calculation, upload, storage, or command-buffer lifetime path. |
| `hw/xbox/nv2a/pgraph/vk/vertex.c` | +125/-7 | Vertex range calculation, upload, storage, or command-buffer lifetime path. |
| `hw/xbox/nv2a/ptimer.c` | +66/-18 | NV2A PTIMER counter, alarm, deadline, or interrupt semantics. |
| `include/qemu/lru.h` | +2/-2 | Generic LRU cache lookup/eviction fast path. |
| `tests/unit/meson.build` | +15/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/ptimer-test-stubs.c` | +10/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-lru-active.c` | +115/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-ptimer.c` | +296/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-texture.c` | +223/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-vertex.c` | +164/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-buffer-size.c` | +66/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-display-reuse.c` | +89/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/xbox-nv2a-ptimer-test-shim.h` | +73/-0 | Focused/regression validation for the implementation contract. |
| `tests/xbox/pgraph-inline-elements/Makefile` | +15/-0 | Focused/regression validation for the implementation contract. |
| `tests/xbox/pgraph-inline-elements/pgraph-inline-elements-test.c` | +51/-0 | Focused/regression validation for the implementation contract. |
| `subprojects/packagefiles/sdl3-3.4.10/0001-windows-guard-partial-clipboard-window.patch` | +8/-0 | Implementation/build/configuration path changed by this PR. |
| `subprojects/sdl3.wrap` | +1/-0 | Implementation/build/configuration path changed by this PR. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest texture state] --> B[Compute source/layout] --> C[Upload/cache decision] --> D[Draw]
    end
    subgraph PR_15[PR #15]
        E[Guest texture state] --> F[PR #15 layout/identity rule] --> G[Validated reuse/copy/fallback] --> H[Draw]
    end
```

## What changed

Crop bordered BC1/BC2/BC3 mip payloads to logical copy extents. - Preserve 14 shared layout ranges for stored addressing. - Retain historical parent-failure/candidate-success evidence below. Main code path: Vulkan bordered cubemap mip copy extent construction. Commits: 15

## Result

Closed historical fix: correctness was qualified on the PR #14 stack, but current-main extraction/qualification was not established.

## Lesson learned

A bordered-cubemap mip-copy repair proven only on a historical stacked branch must be extracted and requalified on current main before it can be treated as current architecture.

## Avoid repeating

Do not carry dependent historical texture fixes forward wholesale or inherit performance claims from the parent stack.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `./`
- `tests/xbox/pgraph-inline-elements/`
- https://github.com/Mainkill1/xemu-perf-tests/blob/bdd9effed6dc4cc30677c3d88d09b27e7b5b597c/docs/pr-metrics-20260909/data/xemu-15.json
- https://github.com/Mainkill1/xemu/blob/4b5ebe231a9d9264403048ae674c4941cd807406/evidence/eng-2026-523-pr15-cubemap/qualification-cb89434e/xiso-expanded-per-test.csv
- https://github.com/Mainkill1/xemu/blob/4b5ebe231a9d9264403048ae674c4941cd807406/evidence/eng-2026-523-pr15-cubemap/qualification-cb89434e/xiso-expanded-group-summary.csv
- https://github.com/Mainkill1/xemu/blob/4b5ebe231a9d9264403048ae674c4941cd807406/evidence/eng-2026-523-pr15-cubemap/qualification-cb89434e/xiso-per-test.csv
- https://github.com/Mainkill1/xemu/blob/4b5ebe231a9d9264403048ae674c4941cd807406/evidence/eng-2026-523-pr15-cubemap/qualification-cb89434e/xiso-results.csv
- https://github.com/Mainkill1/xemu/blob/4b5ebe231a9d9264403048ae674c4941cd807406/evidence/eng-2026-523-pr15-cubemap/qualification-cb89434e/xiso-group-summary.csv
- https://github.com/Mainkill1/xemu/blob/4b5ebe231a9d9264403048ae674c4941cd807406/evidence/eng-2026-523-pr15-cubemap/qualification-cb89434e/REPORT.md
- https://github.com/Mainkill1/xemu/blob/4b5ebe231a9d9264403048ae674c4941cd807406/evidence/eng-2026-523-pr15-cubemap/qualification-cb89434e/retail-results.csv
- https://github.com/Mainkill1/xemu/blob/4b5ebe231a9d9264403048ae674c4941cd807406/evidence/eng-2026-523-pr15-cubemap/qualification-cb89434e/QUALIFICATION-SUMMARY.json
- https://github.com/Mainkill1/xemu/blob/4b5ebe231a9d9264403048ae674c4941cd807406/evidence/eng-2026-523-pr15-cubemap/qualification-cb89434e/RUN-MANIFEST.json
- https://github.com/Mainkill1/xemu/blob/4b5ebe231a9d9264403048ae674c4941cd807406/evidence/eng-2026-523-pr15-cubemap/qualification-cb89434e/SHA256SUMS
- https://github.com/Mainkill1/xemu/blob/4b5ebe231a9d9264403048ae674c4941cd807406/evidence/eng-2026-523-pr14-small-cubemap-stride/qualification/known-parent-failures.json

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #14](https://github.com/Mainkill1/xemu/pull/14)
