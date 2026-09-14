# PR #8 — ENG-2026-450: Grow Vulkan transient vertex buffers on demand

[PR #8](https://github.com/Mainkill1/xemu/pull/8)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `33151b41fda28dc318da777fac12568cffa550c7` (`feature/eng-2026-450-s-pr07-buffer-growth-ubb8eb96f`)
- **Reviewed head:** `33151b41fda28dc318da777fac12568cffa550c7`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `integration/eng-2026-450-s-pr07-reviewed-parent` at `54e557d4dcb88d72b687ee578c4247e86350f81b`
- **Subsystem:** Vulkan buffer / vertex lifetime

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-450: Grow Vulkan transient vertex buffers on demand
- **Why it was attempted:** Observed problem: The historical Vulkan renderer requested about 2.5 GiB of transient vertex-buffer capacity at startup regardless of actual workload demand. Profiling evidence: The historical request fell from 2,684,349,440 bytes to a 16,777,216-byte initial staging/device pair. In the historical PGR2 campaign, working set fell from 2.367 GB to 1.033 GB, private bytes from 7.459 GB to 4.791 GB, and device memory from 3,742 MiB to 2,470 MiB. Suspected cau…
- **Current/final result:** Closed negative/research branch: correctness/allocation behavior was exercised, but no accepted end-to-end performance benefit was established.
- **Lesson:** Growing transient Vulkan vertex buffers on demand can fix allocation pressure, but buffer replacement must preserve references/lifetime and focused forced-completion cells only establish allocation correctness.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/buffer.c` | +109/-3 | Vulkan transient/staging/storage allocation and lifetime. |
| `hw/xbox/nv2a/pgraph/vk/draw.c` | +32/-11 | Vulkan draw preparation/recording and the PR hot-path decision. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +5/-0 | Renderer-owned state needed by the implementation. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest vertex bytes change] --> B[Resolve source/freshness] --> C[Upload/storage ordering] --> D[Draw]
    end
    subgraph PR_8[PR #8]
        E[Guest vertex bytes change] --> F[PR #8 lifetime/bounds rule] --> G[Qualified fast path or safe fallback] --> H[Draw]
    end
```

## What changed

PR commit fb48b0eb19e7fe1b83cc3b8eb9b9e7a3162c29ea introduces the 8 MiB pair and demand-driven capacity helpers. - PR commit 33151b41fda28dc318da777fac12568cffa550c7 changes growth to the measured exact required size. - Main commits 4b2b5c45666fc2f00ad408c9ac4cd9f97215b84d and 6d8d6568c1a2c362d168890d24ef2377a6651207 have identical stable patch IDs to those two PR commits. - Later main commit 629411e183d382963bfcec5b21c3d6e31fd2358d recomputes the requirement after a flush resets the staging offset; this correction is absent from the stale PR head. Main code path: hw/xbox/nv2a/pgraph/vk/buffer.c ; hw/xbox/nv2a/pgraph/vk/draw.c ; hw/xbox/nv2a…

## Result

Closed negative/research branch: correctness/allocation behavior was exercised, but no accepted end-to-end performance benefit was established.

## Lesson learned

Growing transient Vulkan vertex buffers on demand can fix allocation pressure, but buffer replacement must preserve references/lifetime and focused forced-completion cells only establish allocation correctness.

## Avoid repeating

Do not treat successful growth/allocation tests as a retail performance win or replace storage while recorded work can still reference it.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu/blob/a2d0ad66e706f1e298067ff0518ddb815a421339/evidence/eng-2026-450-pr8-buffer-growth/REPORT.md
- https://github.com/Mainkill1/xemu/blob/a2d0ad66e706f1e298067ff0518ddb815a421339/evidence/eng-2026-450-pr8-buffer-growth/QUALIFICATION-SUMMARY.json
- https://github.com/Mainkill1/xemu/blob/a2d0ad66e706f1e298067ff0518ddb815a421339/evidence/eng-2026-450-pr8-buffer-growth/candidate-vulkan-growth-events.csv
- https://github.com/Mainkill1/xemu-perf-tests/pull/5
- https://raw.githubusercontent.com/Mainkill1/xemu/586de4f32c11001c0abe072c3530236f1571b372/evidence/wiki-xiso-per-test/eng-2026-518-active-lru.csv
- `evidence/pr07-buffer-growth`
- `evidence/active-lru-visitation/full-xiso-comparison.json`

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]
