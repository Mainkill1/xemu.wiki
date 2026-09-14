# PR #4 — ENG-2026-523: declare zeta scratch transfer-source usage

[PR #4](https://github.com/Mainkill1/xemu/pull/4)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `f6521c32101e9be396284675045c45b26d8e90ff` (`fix/eng-2026-523-zeta-scratch-transfer-source-u86b2320a`)
- **Reviewed head:** `f6521c32101e9be396284675045c45b26d8e90ff`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `Full-Speed` at `e7bf825d9cf073b38c52f7fba73efd08509913af`
- **Subsystem:** Vulkan buffer / transfer usage

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-523: declare zeta scratch transfer-source usage
- **Why it was attempted:** Base: Full-Speed - Current PR head: f6521c32109c4ad87b9ec116989d9e72c1378149 - Exact-head qualification: pending - Related S-port tested source: 2d50284cd30300998fa38eddceb72de5eb78bf9c - Directly applicable evidence: the focused zeta usage contract and oracle apply to the same narrow three-line resource-usage fix; the full report below qualifies the S port
- **Current/final result:** Closed unmerged: the transfer-source declaration was tested, but affected Vulkan vertex metrics regressed enough to prevent simple acceptance.
- **Lesson:** Vulkan scratch resources must declare every transfer role they actually perform; missing usage flags are a correctness/validation defect, but changing allocation usage can alter performance and needs requalification.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/buffer.c` | +3/-0 | Vulkan transient/staging/storage allocation and lifetime. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Vulkan buffer / transfer usage input] --> B[Existing path] --> C[Observed limitation/cost] --> D[Guest-visible result]
    end
    subgraph PR_4[PR #4]
        E[Vulkan buffer / transfer usage input] --> F[PR #4 change/measurement] --> G[Qualified behavior] --> H[Guest-visible result]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “ENG-2026-523: declare zeta scratch transfer-source usage”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Closed unmerged: the transfer-source declaration was tested, but affected Vulkan vertex metrics regressed enough to prevent simple acceptance.

## Lesson learned

Vulkan scratch resources must declare every transfer role they actually perform; missing usage flags are a correctness/validation defect, but changing allocation usage can alter performance and needs requalification.

## Avoid repeating

Do not assume a usage-flag correctness repair is performance-neutral; retain the exact transfer-source requirement and rerun affected vertex/surface cells.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://raw.githubusercontent.com/Mainkill1/xemu/586de4f32c11001c0abe072c3530236f1571b372/evidence/wiki-xiso-per-test/eng-2026-523-zeta-fix.csv
- `evidence/s-zeta-transfer-src`
- `active/evidence/issue50-query-validation-20260905/validation.md`

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]
