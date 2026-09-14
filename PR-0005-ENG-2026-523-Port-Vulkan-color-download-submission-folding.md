# PR #5 — ENG-2026-523: Port Vulkan color-download submission folding onto Stable S

[PR #5](https://github.com/Mainkill1/xemu/pull/5)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `3f9e6b6fa379420d159a3286d5ce3b3279268540` (`feature/eng-2026-523-s-pr02-color-download-ua6011d65`)
- **Reviewed head:** `3f9e6b6fa379420d159a3286d5ce3b3279268540`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `integration/eng-2026-523-stable-correctness-baseline` at `49a5328eb748fb2617c3720cca9b29f9e0770ec2`
- **Subsystem:** Vulkan surface / readback

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-523: Port Vulkan color-download submission folding onto Stable S
- **Why it was attempted:** Observed problem: Eligible Vulkan color downloads recorded in the active producer command buffer required a separate submission before the completion wait. Profiling evidence: The source path contains an avoidable submit/wait boundary. In the historical paired retail sample, PGR2 Vulkan cadence and tails improved and mean host CPU fell after folding eligible copies into their producer submission. No isolated command-submission counter profile was retained…
- **Current/final result:** Closed historical/negative experiment: no current-main profile established the proposed folding as a useful production optimization.
- **Lesson:** Folding color-download submissions is only safe when readback ordering and guest-visible completion remain intact; historical submission reductions need fresh current-main profiling before reuse.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/surface.c` | +24/-5 | Surface ownership, overlap, readback, upload, or freshness path. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Vulkan surface / readback input] --> B[Existing path] --> C[Observed limitation/cost] --> D[Guest-visible result]
    end
    subgraph PR_5[PR #5]
        E[Vulkan surface / readback input] --> F[PR #5 change/measurement] --> G[Qualified behavior] --> H[Guest-visible result]
    end
```

## What changed

Record eligible color downloads in the active producer command buffer. - Preserve the auxiliary download route for unsupported cases. - The two focused historical patches are already in current main ; do not import the stale branch's 26 branch-only commits. - Current main also recomputes eligibility after buffer-capacity growth, a later safety improvement absent from this head. Main code path: hw/xbox/nv2a/pgraph/vk/surface.c Commits: candidate · PR files

## Result

Closed historical/negative experiment: no current-main profile established the proposed folding as a useful production optimization.

## Lesson learned

Folding color-download submissions is only safe when readback ordering and guest-visible completion remain intact; historical submission reductions need fresh current-main profiling before reuse.

## Avoid repeating

Do not forward-port submission folding just because it reduces a local submit count. Re-establish the current limiting path and readback ordering first.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/blob/bdd9effed6dc4cc30677c3d88d09b27e7b5b597c/docs/pr-metrics-20260909/data/xemu-5.json
- https://raw.githubusercontent.com/Mainkill1/xemu/586de4f32c11001c0abe072c3530236f1571b372/evidence/wiki-xiso-per-test/eng-2026-518-active-lru.csv
- `evidence/pr02-color-download`
- `evidence/morrowind-s-automated-20260905-2305/display-write-timing.json`
- `evidence/active-lru-visitation/full-xiso-comparison.json`

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #57](https://github.com/Mainkill1/xemu/pull/57)
