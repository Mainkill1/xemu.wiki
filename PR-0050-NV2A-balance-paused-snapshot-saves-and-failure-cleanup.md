# PR #50 — NV2A: balance paused snapshot saves and failure cleanup

[PR #50](https://github.com/Mainkill1/xemu/pull/50)

## Status

- **GitHub state:** Merged
- **Disposition at review:** Merged
- **Current head at review:** `bab07eb3892052c5a0ff74245587f9c7e012c113` (`fix/paused-snapshot-save`)
- **Reviewed head:** `bab07eb3892052c5a0ff74245587f9c7e012c113`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `release/eng-2026-523-stable-v2-final` at `bac2cae991a2d359eddfc6836dec3db60fba5618`
- **Subsystem:** Snapshot / lifecycle

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** NV2A: balance paused snapshot saves and failure cleanup
- **Why it was attempted:** Observed problem: Saving an already paused VM skipped NV2A's SAVE VM quiescence notification but still ran the unconditional post-save unlock. The recorded stop → savevm → cont sequence saved successfully and then timed out continuing. Profiling evidence: This is a lifecycle correctness failure, not a throughput bottleneck. Deterministic source-function tests reproduce the paused ownership mismatch, and the Xen write-failure control separately exposed a s…
- **Current/final result:** Merged snapshot correctness fix covering paused save ownership and failure cleanup.
- **Lesson:** Paused snapshot save must hold FIFO/PGRAPH ownership consistently through serialization and balance pause/lock cleanup on every failure path.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/nv2a.c` | +57/-13 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/nv2a.h` | +2/-0 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/nv2a_int.h` | +4/-0 | NV2A guest-visible state or backend translation path. |
| `migration/savevm.c` | +19/-2 | Implementation/build/configuration path changed by this PR. |
| `tests/unit/test-xbox-snapshot-lifecycle.py` | +218/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[VM save / live restore] --> B[Workers/UI/renderer still own host state] --> C[Serialize or replace guest state] --> D[Resume / teardown risk]
    end
    subgraph PR_50[PR #50]
        E[VM save / live restore] --> F[PR #50 ownership experiment] --> G[Quiesce/release required owners] --> H[Resume safely or expose blocker]
    end
```

## What changed

Add explicit snapshot ownership state for paused-save entry. - Keep running saves on existing notifier-owned quiescence. - Hold NV2A ownership through serialization and output completion. - Restore prior halt state and release exactly once on all qualified exits. - Close Xen output on write failure before cleanup returns. - Add deterministic source-function lifecycle coverage. Main code path: NV2A snapshot/save ownership and Xen device-state save cleanup Commits: tested 37e0968cbf0492451edd71ce2728d32c3098086f ; merged as 5151c3887a3fb8b401d3cf6940c59be77ee4a088

## Result

Merged snapshot correctness fix covering paused save ownership and failure cleanup.

## Lesson learned

Paused snapshot save must hold FIFO/PGRAPH ownership consistently through serialization and balance pause/lock cleanup on every failure path.

## Avoid repeating

Do not release/reacquire graphics ownership mid-save or leave pause/locks unbalanced when snapshot output fails.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `docs/performance/paused-snapshot/`

## Related architecture

- [[System-Architecture]]
