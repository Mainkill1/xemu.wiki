# PR #3 — ENG-2026-523: drain query budgets and make draw preparation transactional

[PR #3](https://github.com/Mainkill1/xemu/pull/3)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Integrated
- **Current head at review:** `af750282dead136ebb68a152632a768b4de5b3d5` (`fix/eng-2026-523-query-uniform-draw-failures-uad04fd31`)
- **Reviewed head:** `af750282dead136ebb68a152632a768b4de5b3d5`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `Full-Speed` at `e7bf825d9cf073b38c52f7fba73efd08509913af`
- **Subsystem:** Vulkan draw / query lifetime

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-523: drain query budgets and make draw preparation transactional
- **Why it was attempted:** Base: Full-Speed - Current PR head: af750282de2ba48f6074349032f45765172f82e4 - Exact-head qualification: pending - Directly applicable evidence: source review of this narrow patch only - Related integration evidence below: tested source 3caf5d85423298c62344f8fe44fe9a1176b8ae81 ; integrated source 208e4596832a1f949bd63822d5ddd962c4575067
- **Current/final result:** Closed on GitHub after integration into the target stack: the exact candidate passed correctness, staging/query/failure oracles, retail qualification, and cleanup.
- **Lesson:** Draw preparation should be transactional: drain query capacity before a draw would overflow it, and preserve dirty/retry state so a failed preparation cannot discard required work.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/draw.c` | +67/-13 | Vulkan draw preparation/recording and the PR hot-path decision. |
| `hw/xbox/nv2a/pgraph/vk/perf.c` | +4/-0 | Diagnostic counters/tracing used to attribute the changed path. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +3/-1 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/vk/shaders.c` | +59/-48 | Vulkan shader binding/module caches, descriptors, hybrid routing, and publication. |
| `tests/unit/test-xbox-nv2a-vertex.c` | +27/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Prepare draw] --> B[Consume query / uniform / staging budget] --> C[Capacity/failure after mutation] --> D[Dirty/retry state can be lost]
    end
    subgraph PR_3[PR #3]
        E[Preflight query capacity] --> F[Drain before overflow] --> G[Transactional preparation] --> H[Commit or preserve retry state]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “ENG-2026-523: drain query budgets and make draw preparation transactional”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Closed on GitHub after integration into the target stack: the exact candidate passed correctness, staging/query/failure oracles, retail qualification, and cleanup.

## Lesson learned

Draw preparation should be transactional: drain query capacity before a draw would overflow it, and preserve dirty/retry state so a failed preparation cannot discard required work.

## Avoid repeating

Do not drain query budgets after partially preparing/mutating a draw, and do not clear dirty data on failure.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://raw.githubusercontent.com/Mainkill1/xemu/586de4f32c11001c0abe072c3530236f1571b372/evidence/wiki-xiso-per-test/eng-2026-523-ordered-staging.csv
- `evidence/ordered-vertex-staging`
- `active/evidence/issue50-query-validation-20260905/validation.md`

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]
