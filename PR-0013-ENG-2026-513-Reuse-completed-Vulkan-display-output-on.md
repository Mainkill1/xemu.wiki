# PR #13 — ENG-2026-513: Reuse completed Vulkan display output on cumulative S

[PR #13](https://github.com/Mainkill1/xemu/pull/13)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `971873d940485b9106ac55b2be25c2a0dc18d740` (`feature/eng-2026-513-s-vulkan-display-reuse-u58cd060c`)
- **Reviewed head:** `971873d940485b9106ac55b2be25c2a0dc18d740`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `integration/eng-2026-523-stable-next-acceptance` at `208e4596832a1f949bd63822d5ddd962c4575067`
- **Subsystem:** Vulkan presentation

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-513: Reuse completed Vulkan display output on cumulative S
- **Why it was attempted:** Full validation report mirrored from the project wiki. Wiki page: ENG-2026-513 S Vulkan Display Output Reuse..- Wiki commit: 1731848e8983f5a10c51f2ce6c3101baca145b56 Mapping: validated S port; direct mapping. The report below is copied in full. Its own Baseline, Candidate, Status, and PR fields control where evidence applies; a shared report does not make every linked PR an exact tested head.
- **Current/final result:** Closed unmerged: focused display reuse was approximately neutral while the full OpenGL control showed adverse total/wall movement, so no broad win was accepted.
- **Lesson:** Completed Vulkan display output may be reused only while PVIDEO, pending uploads, surface recreation, and execution-mode changes cannot invalidate it; local reuse cost is not enough without cross-backend controls.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/display-reuse.h` | +74/-0 | Display-output reuse identity and invalidation contract. |
| `hw/xbox/nv2a/pgraph/vk/display.c` | +51/-16 | Display output ownership, reuse, or presentation transport. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +8/-0 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/vk/surface.c` | +14/-0 | Surface ownership, overlap, readback, upload, or freshness path. |
| `tests/unit/meson.build` | +1/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-display-reuse.c` | +89/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Renderer/display work] --> B[Choose/reuse host output] --> C[Presentation path] --> D[Displayed output]
    end
    subgraph PR_13[PR #13]
        E[Renderer/display work] --> F[PR #13 identity/ownership rule] --> G[Validated reuse/transport] --> H[Displayed output]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “ENG-2026-513: Reuse completed Vulkan display output on cumulative S”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Closed unmerged: focused display reuse was approximately neutral while the full OpenGL control showed adverse total/wall movement, so no broad win was accepted.

## Lesson learned

Completed Vulkan display output may be reused only while PVIDEO, pending uploads, surface recreation, and execution-mode changes cannot invalidate it; local reuse cost is not enough without cross-backend controls.

## Avoid repeating

Do not enable display reuse across PVIDEO, pending upload, recreation, or non-TCG boundaries, and do not ignore control-backend regressions when the Vulkan leaf itself is neutral.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://raw.githubusercontent.com/Mainkill1/xemu/586de4f32c11001c0abe072c3530236f1571b372/evidence/wiki-xiso-per-test/eng-2026-513-display-reuse.csv
- `evidence/vulkan-display-reuse/active-lru-parent`

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]
