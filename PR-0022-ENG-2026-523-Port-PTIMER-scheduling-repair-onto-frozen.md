# PR #22 — ENG-2026-523: Port PTIMER scheduling repair onto frozen baseline

[PR #22](https://github.com/Mainkill1/xemu/pull/22)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `3ca12096470a3c6c7bf5e3476ef4f3511723378a` (`fix/eng-2026-523-ptimer-scheduling-3035-port`)
- **Reviewed head:** `3ca12096470a3c6c7bf5e3476ef4f3511723378a`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `integration/eng-2026-523-stable-next-acceptance` at `208e4596832a1f949bd63822d5ddd962c4575067`
- **Subsystem:** Timing / PTIMER

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-523: Port PTIMER scheduling repair onto frozen baseline
- **Why it was attempted:** Issue 19 shows sustained sub-millisecond polling during the PGR2 lag scene. This ports the relevant scheduling behavior from upstream xemu-project/xemu 3035 onto the frozen cumulative baseline while preserving that baseline's existing zero-ratio, overdue-alarm, and snapshot-restore repairs.
- **Current/final result:** Closed unmerged baseline-port experiment used to isolate the PTIMER scheduling hypothesis behind the PGR2 polling scene.
- **Lesson:** Porting the PTIMER scheduling repair onto a frozen baseline isolates whether sustained sub-millisecond polling is caused by PTIMER rather than unrelated branch drift.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/ptimer.c` | +50/-26 | NV2A PTIMER counter, alarm, deadline, or interrupt semantics. |
| `tests/unit/ptimer-test-stubs.c` | +4/-1 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-ptimer.c` | +77/-3 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest/device timing state] --> B[Compute deadline] --> C[Host timer/poll wait] --> D[Callback / guest progress]
    end
    subgraph PR_22[PR #22]
        E[Guest/device timing state] --> F[PR #22 timing rule / attribution] --> G[Qualified deadline/wait decision] --> H[Callback / guest progress]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “ENG-2026-523: Port PTIMER scheduling repair onto frozen baseline”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Closed unmerged baseline-port experiment used to isolate the PTIMER scheduling hypothesis behind the PGR2 polling scene.

## Lesson learned

Porting the PTIMER scheduling repair onto a frozen baseline isolates whether sustained sub-millisecond polling is caused by PTIMER rather than unrelated branch drift.

## Avoid repeating

Do not evaluate timer fixes only on a moving performance stack; use a frozen reference and focused PTIMER tests.

## Docs / evidence

No dedicated docs/evidence path was identified from the PR file list or PR body. Use the linked PR discussion and commit history as the primary record.

## Related architecture

- [[Timing-Clocks-and-Timers]]
