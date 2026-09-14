# PR #21 — ENG-2026-523: Attribute PGR2 short-deadline poll spinning

[PR #21](https://github.com/Mainkill1/xemu/pull/21)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `466741a87fb3fb77eaf69b49be11aee9748070a1` (`research/eng-2026-523-pgr2-poll-spin-attribution`)
- **Reviewed head:** `466741a87fb3fb77eaf69b49be11aee9748070a1`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `integration/eng-2026-523-stable-next-acceptance` at `208e4596832a1f949bd63822d5ddd962c4575067`
- **Subsystem:** Timing / main loop

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-523: Attribute PGR2 short-deadline poll spinning
- **Why it was attempted:** The PGR2 lag objective keeps the xemu main-loop thread near one full logical core. Profiling found 26,531 samples in Windows QPC 128-bit division, then source review showed that those reads occur inside the XBOX short-deadline busy wait in qemu poll ns() .
- **Current/final result:** Closed diagnostic experiment: QPC-only timing changes produced small movement and did not establish the root cause or a general speedup.
- **Lesson:** Short-deadline spin diagnosis must separate clock-read cost from deadline ownership and poll-loop behavior; a QPC-only change showed only small mixed movement.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `include/qemu/timer.h` | +11/-0 | QEMU timer, deadline, or wakeup infrastructure. |
| `util/qemu-timer-common.c` | +4/-0 | QEMU timer, deadline, or wakeup infrastructure. |
| `util/qemu-timer.c` | +156/-1 | QEMU timer, deadline, or wakeup infrastructure. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest/device timing state] --> B[Compute deadline] --> C[Host timer/poll wait] --> D[Callback / guest progress]
    end
    subgraph PR_21[PR #21]
        E[Guest/device timing state] --> F[PR #21 timing rule / attribution] --> G[Qualified deadline/wait decision] --> H[Callback / guest progress]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “ENG-2026-523: Attribute PGR2 short-deadline poll spinning”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Closed diagnostic experiment: QPC-only timing changes produced small movement and did not establish the root cause or a general speedup.

## Lesson learned

Short-deadline spin diagnosis must separate clock-read cost from deadline ownership and poll-loop behavior; a QPC-only change showed only small mixed movement.

## Avoid repeating

Do not blame QPC/clock reads from poll frequency alone or claim a win from one counterbalanced pair.

## Docs / evidence

No dedicated docs/evidence path was identified from the PR file list or PR body. Use the linked PR discussion and commit history as the primary record.

## Related architecture

- [[Timing-Clocks-and-Timers]]
