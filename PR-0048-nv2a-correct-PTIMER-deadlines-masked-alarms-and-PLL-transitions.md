# PR #48 — nv2a: correct PTIMER deadlines, masked alarms and PLL transitions

[PR #48](https://github.com/Mainkill1/xemu/pull/48)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `cd5af56967f6d4e5c521de3d98bfe64a6872b7f9` (`fix/ptimer-future-deadlines`)
- **Reviewed head:** `cd5af56967f6d4e5c521de3d98bfe64a6872b7f9`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `release/eng-2026-523-stable-v2-final` at `5151c3887a3fb8b401d3cf6940c59be77ee4a088`
- **Subsystem:** Timing

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** nv2a: correct PTIMER deadlines, masked alarms and PLL transitions
- **Why it was attempted:** Observed problem: PTIMER deadlines could truncate early, masked alarms could retain callbacks, acknowledgment/unmask could resurrect state, and PLL changes could leave stale deadlines. Profiling evidence: Correctness controls observed 4 ns versus 5 ns, 0 ns versus 5 ns, 19 ns versus 10 ns, overflow to 0, a queued masked callback, and stale 8 ns versus required 81 ns deadlines. Callback/wakeup cost was not measured. Suspected cause: Truncating clock conver…
- **Current/final result:** Closed historical/negative branch superseded by later PTIMER work; retained as requirements/evidence rather than current architecture.
- **Lesson:** PTIMER fixes spanning masked alarms, deadline conversion, and PLL transitions need one coherent state model; superseded branches should feed successor requirements instead of being maintained in parallel.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/nv2a.c` | +6/-2 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/nv2a_int.h` | +3/-1 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pramdac.c` | +3/-3 | NV2A clock/PLL state that affects PTIMER or display timing. |
| `hw/xbox/nv2a/ptimer.c` | +115/-35 | NV2A PTIMER counter, alarm, deadline, or interrupt semantics. |
| `tests/unit/meson.build` | +1/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/ptimer-test-stubs.c` | +3/-1 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-ptimer.c` | +357/-13 | Focused/regression validation for the implementation contract. |
| `tests/unit/xbox-nv2a-ptimer-test-shim.h` | +9/-1 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest/device timing state] --> B[Compute deadline] --> C[Host timer/poll wait] --> D[Callback / guest progress]
    end
    subgraph PR_48[PR #48]
        E[Guest/device timing state] --> F[PR #48 timing rule / attribution] --> G[Qualified deadline/wait decision] --> H[Callback / guest progress]
    end
```

## What changed

Correct deadline inversion, wrap handling, and saturation. - Add alarm armed lifecycle and callback cancellation. - Route PLL changes through PTIMER handling and version VMState recovery. Main code path: NV2A PTIMER/PRAMDAC scheduling, IRQ state, and VMState. Commits: 48

## Result

Closed historical/negative branch superseded by later PTIMER work; retained as requirements/evidence rather than current architecture.

## Lesson learned

PTIMER fixes spanning masked alarms, deadline conversion, and PLL transitions need one coherent state model; superseded branches should feed successor requirements instead of being maintained in parallel.

## Avoid repeating

Do not duplicate PTIMER repairs across historical branches. Verify the successor explicitly covers each required behavior, then archive the old route.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `docs/performance/ptimer-deadlines/`
- https://github.com/Mainkill1/xemu-perf-tests/blob/bdd9effed6dc4cc30677c3d88d09b27e7b5b597c/docs/pr-metrics-20260909/data/xemu-48.json

## Related architecture

- [[Timing-Clocks-and-Timers]]

**Related PRs referenced by this PR:**
- [PR #59](https://github.com/Mainkill1/xemu/pull/59)
- [PR #50](https://github.com/Mainkill1/xemu/pull/50)
