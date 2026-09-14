# PR #81 — NV2A: replace PTIMER host scheduling with explicit deadlines

[PR #81](https://github.com/Mainkill1/xemu/pull/81)

## Status

- **GitHub state:** Open draft
- **Disposition at review:** HOLD
- **Current head at review:** `98f1a7a49cb7a6ccb8feba20438dc86f9ead58d5` (`feature/ptimer-v2-core`)
- **Reviewed head:** `98f1a7a49cb7a6ccb8feba20438dc86f9ead58d5`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `9148241de690617ac0a21a26b41858585c1e3cab`
- **Subsystem:** Timing

**Review freshness:** current at the reviewed head. Before acting on this open/draft PR, compare the live GitHub head with **Reviewed head** below. If it differs, treat implementation details, file impact, flow, and result qualification as stale until re-reviewed. The historical lesson remains valid unless newer evidence explicitly overturns it.

## At a glance

- **What it changes:** NV2A: replace PTIMER host scheduling with explicit deadlines
- **Why it was attempted:** Latest repeat on the same head: an additional OpenGL PGR2 full-start pair was tied (guest p99 34.028 → 33.957 ms). A third OpenGL Morrowind pair again favored previous main: guest display-write cadence -2.42% (34.597 → 33.761/s), p95 -1.09% , p99 -1.89% . The two earlier pairs exceeded the 2% p99 gate, so this repeat does not lift the performance hold . Exact supplemental run records. No product code changed for this repeat.
- **Current/final result:** Open draft/HOLD: the explicit-deadline state machine is structurally clearer, but retail qualification remains mixed/adverse in required controls.
- **Lesson:** Explicit keep/cancel/replace PTIMER deadline ownership can make scheduling easier to reason about, but fewer host timer operations are not a performance result; retail qualification can still regress.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/meson.build` | +1/-0 | Build registration for new/changed implementation or test units. |
| `hw/xbox/nv2a/nv2a.c` | +6/-2 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/nv2a_int.h` | +5/-1 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pramdac.c` | +3/-3 | NV2A clock/PLL state that affects PTIMER or display timing. |
| `hw/xbox/nv2a/ptimer.c` | +189/-36 | NV2A PTIMER counter, alarm, deadline, or interrupt semantics. |
| `hw/xbox/nv2a/ptimer_core.c` | +40/-0 | NV2A PTIMER counter, alarm, deadline, or interrupt semantics. |
| `hw/xbox/nv2a/ptimer_core.h` | +44/-0 | NV2A PTIMER counter, alarm, deadline, or interrupt semantics. |
| `tests/unit/meson.build` | +3/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/ptimer-test-stubs.c` | +7/-1 | Focused/regression validation for the implementation contract. |
| `tests/unit/ptimer-test.h` | +2/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-ptimer.c` | +668/-13 | Focused/regression validation for the implementation contract. |
| `tests/unit/xbox-nv2a-ptimer-test-shim.h` | +12/-1 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest/device timing state] --> B[Compute deadline] --> C[Host timer/poll wait] --> D[Callback / guest progress]
    end
    subgraph PR_81[PR #81]
        E[Guest/device timing state] --> F[PR #81 timing rule / attribution] --> G[Qualified deadline/wait decision] --> H[Callback / guest progress]
    end
```

## What changed

ptimer.c , nv2a.c , pramdac.c : semantic repair and clock/snapshot integration. - ptimer core.{h,c} : pure queue decision and reusable-schedule checks; host state is derived and not migrated. - Production PTIMER fixture from 59 adapted to current main , with operation counters and new ACK/masked/callback/restore cases. Existing newer test targets remain in place. - Implementation plan.

## Result

Open draft/HOLD: the explicit-deadline state machine is structurally clearer, but retail qualification remains mixed/adverse in required controls.

## Lesson learned

Explicit keep/cancel/replace PTIMER deadline ownership can make scheduling easier to reason about, but fewer host timer operations are not a performance result; retail qualification can still regress.

## Avoid repeating

Do not merge a timer redesign on timer-operation counts alone. Preserve virtual-time phase/rounding and require matched retail OpenGL/Vulkan evidence.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `docs/performance/`
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr81-ptimer-v2-core/docs/evidence/pr81-ptimer-v2-core-20260912/supplement-20260912/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/pull/31
- https://github.com/Mainkill1/xemu-perf-tests/issues/10
- `docs/evidence/pr81-ptimer-v2-core-20260912/supplement-20260912/REPORT.md`

## Related architecture

- [[Timing-Clocks-and-Timers]]

**Related PRs referenced by this PR:**
- [PR #59](https://github.com/Mainkill1/xemu/pull/59)
- [PR #10](https://github.com/Mainkill1/xemu/pull/10)
