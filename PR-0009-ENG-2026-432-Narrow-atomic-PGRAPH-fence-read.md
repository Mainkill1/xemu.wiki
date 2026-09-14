# PR #9 — ENG-2026-432: Narrow atomic PGRAPH fence read

[PR #9](https://github.com/Mainkill1/xemu/pull/9)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `67178d0af1e9b7e4a4019dd5c2c77e9045ae8b3b` (`feature/eng-2026-432-s-pr08-fence-fastpath-u215c1e13`)
- **Reviewed head:** `67178d0af1e9b7e4a4019dd5c2c77e9045ae8b3b`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `integration/eng-2026-432-s-pr08-reviewed-parent` at `d03cc91c0d5ee82ea10c9b4782042aeec0299ee1`
- **Subsystem:** NV2A / PGRAPH

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-432: Narrow atomic PGRAPH fence read
- **Why it was attempted:** Observed problem: Xbox software can busy-poll NV PGRAPH PATT COLOR0 as a GPU fence. Every exact 32-bit poll took pgraph.lock , contending with the worker that advances the fence. Profiling evidence: The exact baseline-v2 pair shows large PGR2 cadence and tail improvements after restoring the narrow fast path. A direct lock-wait/call-rate profile was not published, and resource results show higher host CPU while more guest work completes. Suspected cause:…
- **Current/final result:** Closed negative experiment: higher CPU accompanied more completed work, so per-unit efficiency and a net win were not established.
- **Lesson:** A narrower atomic PGRAPH fence read can increase completed guest work while also raising host CPU; throughput and per-unit efficiency must be separated before calling it an optimization.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/pgraph.c` | +30/-1 | Shared PGRAPH guest-state/method handling and renderer boundary. |
| `hw/xbox/nv2a/pgraph/pgraph.h` | +16/-0 | Shared PGRAPH state/interface declarations. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[NV2A / PGRAPH input] --> B[Existing path] --> C[Observed limitation/cost] --> D[Guest-visible result]
    end
    subgraph PR_9[PR #9]
        E[NV2A / PGRAPH input] --> F[PR #9 change/measurement] --> G[Qualified behavior] --> H[Guest-visible result]
    end
```

## What changed

Atomically access the existing pg- regs [NV PGRAPH PATT COLOR0] slot for exact 32-bit reads; no separate fence value is added. - Change only the method writer to use smp wmb() and pgraph reg w atomic() . - Keep reset, VMState/load, other widths, other registers, and their existing paths unchanged. - Current main and fixed baseline already contain the same implementation through upstream commit bc8bef11 ; their complete files also contain later unrelated changes. Main code path: hw/xbox/nv2a/pgraph/pgraph.c ; pgraph.h Commits: historical candidate · original upstream implementation · current main · PR files Attribution: The original upstream…

## Result

Closed negative experiment: higher CPU accompanied more completed work, so per-unit efficiency and a net win were not established.

## Lesson learned

A narrower atomic PGRAPH fence read can increase completed guest work while also raising host CPU; throughput and per-unit efficiency must be separated before calling it an optimization.

## Avoid repeating

Do not equate “more PGR2 work completed” with better efficiency when CPU cost rises; normalize against guest progress and verify the synchronization contract.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu/blob/fa496900e156abd893168c351cc8cbfd8a5e3755/evidence/eng-2026-432-pr9-fence-fastpath-baseline-v2/REPORT.md
- https://github.com/Mainkill1/xemu/blob/fa496900e156abd893168c351cc8cbfd8a5e3755/evidence/eng-2026-432-pr9-fence-fastpath-baseline-v2/xiso-per-test.csv
- https://github.com/Mainkill1/xemu/blob/fa496900e156abd893168c351cc8cbfd8a5e3755/evidence/eng-2026-432-pr9-fence-fastpath-baseline-v2/RUN-MANIFEST.json
- https://github.com/Mainkill1/xemu/blob/fa496900e156abd893168c351cc8cbfd8a5e3755/evidence/eng-2026-432-pr9-fence-fastpath-baseline-v2/QUALIFICATION-SUMMARY.json
- https://github.com/Mainkill1/xemu/blob/fa496900e156abd893168c351cc8cbfd8a5e3755/evidence/eng-2026-432-pr9-fence-fastpath-baseline-v2/pgr2-results.csv
- https://github.com/Mainkill1/xemu/blob/fa496900e156abd893168c351cc8cbfd8a5e3755/evidence/eng-2026-432-pr9-fence-fastpath-baseline-v2/morrowind-results.csv
- https://github.com/Mainkill1/xemu/blob/fa496900e156abd893168c351cc8cbfd8a5e3755/evidence/eng-2026-432-pr9-fence-fastpath-baseline-v2/xiso-group-summary.csv

## Related architecture

- [[NV2A-Graphics-Architecture]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]
