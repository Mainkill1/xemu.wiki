# PR #12 — ENG-2026-523: Hold Vulkan texture pipeline fast path after GPU-load gate

[PR #12](https://github.com/Mainkill1/xemu/pull/12)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** HOLD / historical
- **Current head at review:** `4190822eb6f4cae65bbb57254d98290a8812af26` (`feature/eng-2026-523-s-vk-texture-pipeline-fastpath-udd8eff36`)
- **Reviewed head:** `4190822eb6f4cae65bbb57254d98290a8812af26`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `integration/eng-2026-523-stable-next-acceptance` at `208e4596832a1f949bd63822d5ddd962c4575067`
- **Subsystem:** Vulkan texture fast path

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-523: Hold Vulkan texture pipeline fast path after GPU-load gate
- **Why it was attempted:** Full validation report mirrored from the project wiki. Wiki page: ENG-2026-523 S Vulkan Texture Pipeline Fastpath..- Wiki commit: 1731848e8983f5a10c51f2ce6c3101baca145b56 Mapping: S port; held result; direct mapping. The report below is copied in full. Its own Baseline, Candidate, Status, and PR fields control where evidence applies; a shared report does not make every linked PR an exact tested head.
- **Current/final result:** Closed/HOLD: correctness and Morrowind progression passed and focused sampler timing improved slightly, but PGR2 Vulkan GPU/power increased enough to block acceptance.
- **Lesson:** A focused texture/sampler fast path can improve a micro-cell while still failing the GPU-load/power acceptance gate; local CPU savings do not outweigh broader GPU cost.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/draw.c` | +7/-2 | Vulkan draw preparation/recording and the PR hot-path decision. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest texture state] --> B[Compute source/layout] --> C[Upload/cache decision] --> D[Draw]
    end
    subgraph PR_12[PR #12]
        E[Guest texture state] --> F[PR #12 layout/identity rule] --> G[Validated reuse/copy/fallback] --> H[Draw]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “ENG-2026-523: Hold Vulkan texture pipeline fast path after GPU-load gate”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Closed/HOLD: correctness and Morrowind progression passed and focused sampler timing improved slightly, but PGR2 Vulkan GPU/power increased enough to block acceptance.

## Lesson learned

A focused texture/sampler fast path can improve a micro-cell while still failing the GPU-load/power acceptance gate; local CPU savings do not outweigh broader GPU cost.

## Avoid repeating

Do not merge the fast path from sampler-only gains. Require the GPU-load gate, PGR2 controls, and full-suite qualification.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://raw.githubusercontent.com/Mainkill1/xemu/586de4f32c11001c0abe072c3530236f1571b372/evidence/wiki-xiso-per-test/eng-2026-523-texture-fastpath.csv
- `evidence/vk-texture-pipeline-fastpath`

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #64](https://github.com/Mainkill1/xemu/pull/64)
