# PR #23 — ENG-2026-523: Attribute PGR2 main-loop deadline owners

[PR #23](https://github.com/Mainkill1/xemu/pull/23)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `e4874c74ccf9b7aa40450a38f9bf86642caabd18` (`research/eng-2026-523-pgr2-deadline-owner-attribution`)
- **Reviewed head:** `e4874c74ccf9b7aa40450a38f9bf86642caabd18`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `fix/eng-2026-523-ptimer-scheduling-3035-port` at `3ca12096470a3c6c7bf5e3476ef4f3511723378a`
- **Subsystem:** Timing / main loop

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-523: Attribute PGR2 main-loop deadline owners
- **Why it was attempted:** Issue 19 proves that the Windows main loop spends about 17.6 seconds per 60-second PGR2 capture spinning on 250–750 microsecond waits. The existing profile sees only the final timeout and cannot identify who requested it.
- **Current/final result:** Closed diagnostic: added attribution needed to identify who owned the short PGR2 deadlines rather than only observing the final timeout.
- **Lesson:** The final event-loop timeout value is insufficient to diagnose short-deadline spinning; instrument which subsystem requested each deadline and against which clock.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `include/qemu/timer.h` | +38/-0 | QEMU timer, deadline, or wakeup infrastructure. |
| `util/main-loop.c` | +29/-0 | Main event-loop polling, deadline ownership, or wait behavior. |
| `util/qemu-timer-common.c` | +4/-0 | QEMU timer, deadline, or wakeup infrastructure. |
| `util/qemu-timer.c` | +508/-1 | QEMU timer, deadline, or wakeup infrastructure. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest/device timing state] --> B[Compute deadline] --> C[Host timer/poll wait] --> D[Callback / guest progress]
    end
    subgraph PR_23[PR #23]
        E[Guest/device timing state] --> F[PR #23 timing rule / attribution] --> G[Qualified deadline/wait decision] --> H[Callback / guest progress]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “ENG-2026-523: Attribute PGR2 main-loop deadline owners”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Closed diagnostic: added attribution needed to identify who owned the short PGR2 deadlines rather than only observing the final timeout.

## Lesson learned

The final event-loop timeout value is insufficient to diagnose short-deadline spinning; instrument which subsystem requested each deadline and against which clock.

## Avoid repeating

Do not optimize the wait primitive until deadline ownership is attributed; otherwise the real high-frequency timer producer remains untouched.

## Docs / evidence

No dedicated docs/evidence path was identified from the PR file list or PR body. Use the linked PR discussion and commit history as the primary record.

## Related architecture

- [[Timing-Clocks-and-Timers]]

**Related PRs referenced by this PR:**
- [PR #22](https://github.com/Mainkill1/xemu/pull/22)
- [PR #21](https://github.com/Mainkill1/xemu/pull/21)
