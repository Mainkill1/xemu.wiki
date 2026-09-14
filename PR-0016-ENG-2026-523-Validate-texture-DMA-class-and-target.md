# PR #16 — ENG-2026-523: Validate texture DMA class and target

[PR #16](https://github.com/Mainkill1/xemu/pull/16)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `37823ccf18263764c82ceb6698201330a22a6c65` (`fix/eng-2026-523-texture-dma-contract-ue7eb6770`)
- **Reviewed head:** `37823ccf18263764c82ceb6698201330a22a6c65`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `fix/eng-2026-523-cumulative-s-vulkan-bordered-cubemap-copy-ueda1ccde` at `cb89434e45a5191eda85abba25812192fe1c9b21`
- **Subsystem:** NV2A texture / DMA

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-523: Validate texture DMA class and target
- **Why it was attempted:** Observed problem: Texture and palette resolution could pass unsupported decoded DMA class or target through the normal VRAM address path. Profiling evidence: N/A — no matched current-main profile exists; historical evidence remains below. Suspected cause: The descriptor contract was checked too late in the resolution path. Why this is worth investigating: A malformed descriptor must be rejected before it can influence VRAM mapping.
- **Current/final result:** Closed historical validation branch establishing texture DMA class/target coverage for the tested source state.
- **Lesson:** Texture DMA validation must include DMA class/target semantics in addition to address bounds; correctness coverage is not a performance acceptance result.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/texture-layout.h` | +12/-0 | Shared texture byte-span, mip, and face-layout calculations. |
| `hw/xbox/nv2a/pgraph/texture.c` | +5/-0 | Texture source identity, cache, upload, binding, or freshness path. |
| `tests/unit/test-xbox-nv2a-texture.c` | +28/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest report / DMA request] --> B[Map and validate target] --> C[Queue/write completion] --> D[Guest observes result]
    end
    subgraph PR_16[PR #16]
        E[Guest report / DMA request] --> F[PR #16 bounded rule] --> G[Valid path or explicit reject] --> H[Guest observes result]
    end
```

## What changed

Add early texture/palette DMA class and target validation. - Keep valid address masking and VRAM bounds checks after validation. - Retain historical layout-unit evidence below. Main code path: NV2A texture/palette DMA address resolution. Commits: 16

## Result

Closed historical validation branch establishing texture DMA class/target coverage for the tested source state.

## Lesson learned

Texture DMA validation must include DMA class/target semantics in addition to address bounds; correctness coverage is not a performance acceptance result.

## Avoid repeating

Do not treat a passed DMA validation suite as proof the texture path is faster, and do not validate only addresses while ignoring target/class identity.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/blob/bdd9effed6dc4cc30677c3d88d09b27e7b5b597c/docs/pr-metrics-20260909/data/xemu-16.json

## Related architecture

- [[Memory-and-DMA]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #18](https://github.com/Mainkill1/xemu/pull/18)
- [PR #15](https://github.com/Mainkill1/xemu/pull/15)
