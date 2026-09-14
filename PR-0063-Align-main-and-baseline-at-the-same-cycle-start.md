# PR #63 — Align main and baseline at the same cycle-start commit

[PR #63](https://github.com/Mainkill1/xemu/pull/63)

## Status

- **GitHub state:** Merged
- **Disposition at review:** Merged
- **Current head at review:** `9e1b8d51a7db37e03aeb7e2287e43165868cf435` (`fix/align-cycle-start`)
- **Reviewed head:** `9e1b8d51a7db37e03aeb7e2287e43165868cf435`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `a63577c8b726fa7500d4c0b882422b8042690488`
- **Subsystem:** Testing / benchmarking

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** Align main and baseline at the same cycle-start commit
- **Why it was attempted:** Start the optimization cycle with main and baseline at the exact same commit, including workflow documentation. After this merge, tag its final commit as baseline/cycle-01-start and fast-forward baseline to it. Subsequent accepted PRs and patches advance main only; baseline changes rarely and deliberately.
- **Current/final result:** Merged benchmark-alignment change; no emulator code, build settings, tests, or runtime configuration changed.
- **Lesson:** Reference and candidate measurements must start from equivalent cycle/run boundaries; misaligned starts can dominate small deltas without any code change.

## Code impact

No implementation-bearing source/header/test/build/config/UI files were reported. This PR is documentation/evidence-only; use the Docs / evidence section for its working-material location.

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Development/performance evidence] --> B[Ambiguous or moving reference] --> C[Review decision] --> D[Future work]
    end
    subgraph PR_63[PR #63]
        E[Development/performance evidence] --> F[PR #63 workflow rule] --> G[Stable/interpretable record] --> H[Future work]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “Align main and baseline at the same cycle-start commit”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Merged benchmark-alignment change; no emulator code, build settings, tests, or runtime configuration changed.

## Lesson learned

Reference and candidate measurements must start from equivalent cycle/run boundaries; misaligned starts can dominate small deltas without any code change.

## Avoid repeating

Do not rebuild or retest emulator code when the discrepancy is only measurement-window alignment; fix cycle/start synchronization first.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `./`
- `docs/performance/`
- `docs/`

## Related architecture

- [[Performance-Methodology]]

**Related PRs referenced by this PR:**
- [PR #51](https://github.com/Mainkill1/xemu/pull/51)
- [PR #59](https://github.com/Mainkill1/xemu/pull/59)
- [PR #62](https://github.com/Mainkill1/xemu/pull/62)
