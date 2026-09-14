# PR #59 — nv2a: preserve masked PTIMER state and correct future deadlines

[PR #59](https://github.com/Mainkill1/xemu/pull/59)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / superseded
- **Current head at review:** `0043629b0bc13d2b34a1bf3c1008171ad8eecb8f` (`fix/ptimer-main-qualification`)
- **Reviewed head:** `0043629b0bc13d2b34a1bf3c1008171ad8eecb8f`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `bd1fecb93353272dda2a810991e28945de35b665`
- **Subsystem:** Timing

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** nv2a: preserve masked PTIMER state and correct future deadlines
- **Why it was attempted:** Observed problem: A genuinely future alarm can truncate to an early or same-time host deadline. Masked alarms retain host callbacks because guest alarm state is coupled to the timer object. Profiling evidence: Historical exact-baseline negative controls reproduce five addressed arithmetic/state failures. The new paired snapshot captures show variable adverse tails; callback/wakeup cost has not been attributed. Suspected cause: The correctness defects invo…
- **Current/final result:** Closed historical PTIMER repair/research; later deadline work superseded portions of the approach and retained its required semantics as input.
- **Lesson:** PTIMER work must separate guest-visible timer semantics from host scheduling mechanics; masked state, phase-aware deadline conversion, and clock/PLL changes all belong to the correctness contract.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/nv2a.c` | +6/-2 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/nv2a_int.h` | +3/-1 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pramdac.c` | +3/-3 | NV2A clock/PLL state that affects PTIMER or display timing. |
| `hw/xbox/nv2a/ptimer.c` | +115/-35 | NV2A PTIMER counter, alarm, deadline, or interrupt semantics. |
| `tests/unit/meson.build` | +1/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/ptimer-test-stubs.c` | +3/-1 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-ptimer.c` | +552/-13 | Focused/regression validation for the implementation contract. |
| `tests/unit/xbox-nv2a-ptimer-test-shim.h` | +9/-1 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest/device timing state] --> B[Compute deadline] --> C[Host timer/poll wait] --> D[Callback / guest progress]
    end
    subgraph PR_59[PR #59]
        E[Guest/device timing state] --> F[PR #59 timing rule / attribution] --> G[Qualified deadline/wait decision] --> H[Callback / guest progress]
    end
```

## What changed

Existing PR repair: explicit armed state, masked/stopped handling, acknowledgment and clock/PLL reconciliation, deadline arithmetic, NV2A v5 state and supported v4 reconstruction. - Latest commit only: add 46 observation-order cases to tests/unit/test-xbox-nv2a-ptimer.c . Core frequency, ratio, TIME, restart and actual NVPLL writes are exercised with poll/callback/masked/pending/acknowledgment controls. - Preserve the existing runtime and generic timer policy during attribution. A due-now callback after an alarm becomes overdue is characterized separately from the incorrect zero-delay scheduling of a future alarm. Main code path: NV2A PTIMER…

## Result

Closed historical PTIMER repair/research; later deadline work superseded portions of the approach and retained its required semantics as input.

## Lesson learned

PTIMER work must separate guest-visible timer semantics from host scheduling mechanics; masked state, phase-aware deadline conversion, and clock/PLL changes all belong to the correctness contract.

## Avoid repeating

Do not treat fewer host timer operations as proof of improvement or maintain competing PTIMER fixes in parallel without proving which semantics each covers.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/blob/fec867ab048ef52c783a5582cd4045756655ffd4/docs/evidence/pr59-ptimer-attribution-20260910/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/3df6e13ba17c59a41e481bf7fd2813f86e0d44b1/docs/evidence/pr59-ptimer-attribution-20260910/FOLLOWUP.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/3df6e13ba17c59a41e481bf7fd2813f86e0d44b1/docs/evidence/pr59-ptimer-attribution-20260910/TRACE-ATTRIBUTION.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/fec867ab048ef52c783a5582cd4045756655ffd4/docs/evidence/pr59-ptimer-attribution-20260910/retained-artifacts.json
- https://github.com/Mainkill1/xemu-perf-tests/blob/fec867ab048ef52c783a5582cd4045756655ffd4/docs/evidence/pr59-ptimer-attribution-20260910/per-run.csv
- https://github.com/Mainkill1/xemu-perf-tests/blob/fec867ab048ef52c783a5582cd4045756655ffd4/docs/evidence/pr59-ptimer-attribution-20260910/frame-intervals.csv.gz
- https://github.com/Mainkill1/xemu-perf-tests/blob/fec867ab048ef52c783a5582cd4045756655ffd4/docs/evidence/pr59-ptimer-attribution-20260910/historical-pr59-description-8da17c3e.md
- https://github.com/Mainkill1/xemu-perf-tests/pull/14
- https://github.com/Mainkill1/xemu-perf-tests/blob/fec867ab048ef52c783a5582cd4045756655ffd4/docs/evidence/pr59-ptimer-attribution-20260910/fixed-work-admission.json
- https://github.com/Mainkill1/xemu-perf-tests/blob/b180091ccfc14d198426a0802b4cb5c9ad7153cc/docs/evidence/baseline-campaign-20260909/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/issues/24
- https://github.com/Mainkill1/xemu-perf-tests/blob/3df6e13ba17c59a41e481bf7fd2813f86e0d44b1/docs/evidence/pr59-ptimer-attribution-20260910/trace-provenance.json
- https://github.com/Mainkill1/xemu-perf-tests/blob/3df6e13ba17c59a41e481bf7fd2813f86e0d44b1/docs/evidence/pr59-ptimer-attribution-20260910/clipped-scheduler-intervals.csv.gz
- https://github.com/Mainkill1/xemu-perf-tests/blob/fec867ab048ef52c783a5582cd4045756655ffd4/docs/evidence/pr59-ptimer-attribution-20260910/runs.json
- https://github.com/Mainkill1/xemu-perf-tests/blob/fec867ab048ef52c783a5582cd4045756655ffd4/docs/evidence/pr59-ptimer-attribution-20260910/paired-results.json
- https://github.com/Mainkill1/xemu-perf-tests/blob/fec867ab048ef52c783a5582cd4045756655ffd4/docs/evidence/pr59-ptimer-attribution-20260910/manifest.json

## Related architecture

- [[Timing-Clocks-and-Timers]]
