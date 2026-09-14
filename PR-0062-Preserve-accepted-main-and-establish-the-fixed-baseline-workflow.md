# PR #62 — Preserve accepted main and establish the fixed baseline workflow

[PR #62](https://github.com/Mainkill1/xemu/pull/62)

## Status

- **GitHub state:** Merged
- **Disposition at review:** Merged
- **Current head at review:** `22008c3035a2df62e632c9fdad44dcfd526db9c7` (`fix/repository-workflow`)
- **Reviewed head:** `22008c3035a2df62e632c9fdad44dcfd526db9c7`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `bd1fecb93353272dda2a810991e28945de35b665`
- **Subsystem:** Testing / benchmarking

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** Preserve accepted main and establish the fixed baseline workflow
- **Why it was attempted:** The owner confirmed existing main as the stable accepted baseline, including its known fixes and testing addons. This PR documents that decision and establishes a fixed reference without changing emulator behavior or replacing the product tree.
- **Current/final result:** Merged workflow/documentation change establishing a fixed reference while preserving accepted main.
- **Lesson:** Keep accepted main separate from a frozen benchmark baseline so historical evidence stays reproducible while product development continues.

## Code impact

No implementation-bearing source/header/test/build/config/UI files were reported. This PR is documentation/evidence-only; use the Docs / evidence section for its working-material location.

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Development/performance evidence] --> B[Ambiguous or moving reference] --> C[Review decision] --> D[Future work]
    end
    subgraph PR_62[PR #62]
        E[Development/performance evidence] --> F[PR #62 workflow rule] --> G[Stable/interpretable record] --> H[Future work]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “Preserve accepted main and establish the fixed baseline workflow”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Merged workflow/documentation change establishing a fixed reference while preserving accepted main.

## Lesson learned

Keep accepted main separate from a frozen benchmark baseline so historical evidence stays reproducible while product development continues.

## Avoid repeating

Do not move the fixed baseline whenever main changes, and do not use the benchmark baseline branch as the product tree.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `./`
- `docs/performance/`
- `docs/`
- https://github.com/Mainkill1/xemu-perf-tests/blob/1f5cc9d8629df9a9157d676c39545595e799a37a/docs/evidence/baseline-campaign-20260909/REPORT.md
- `docs/evidence/baseline-campaign-20260909/REPORT.md`

## Related architecture

- [[Performance-Methodology]]

**Related PRs referenced by this PR:**
- [PR #51](https://github.com/Mainkill1/xemu/pull/51)
- [PR #59](https://github.com/Mainkill1/xemu/pull/59)
