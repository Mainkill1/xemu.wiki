# PR #54 — Diagnostic: attribute TCG lookups and dirty TLB scans on main

[PR #54](https://github.com/Mainkill1/xemu/pull/54)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `504a7e72637fb54787f01db2a254265a85433548` (`research/main-cause-counters`)
- **Reviewed head:** `504a7e72637fb54787f01db2a254265a85433548`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `bd1fecb93353272dda2a810991e28945de35b665`
- **Subsystem:** CPU / TCG

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** Diagnostic: attribute TCG lookups and dirty TLB scans on main
- **Why it was attempted:** Observed problem: The uninstrumented trace identified frequent TCG returns but did not name which return sites dominated the observed polling work. Profiling evidence: One diagnostic capture per renderer recorded 39,262 sampled NULL returns on Vulkan and 14,289 on OpenGL. More than 99% were attributed to the STI/shadow pair. Suspected cause: STI and its interrupt-shadow instruction return through the dispatcher as separate transitions in the observed poll…
- **Current/final result:** Closed diagnostic/negative branch that established attribution data rather than a shippable CPU optimization.
- **Lesson:** Attribute why TCG returns to the dispatcher before attempting to reduce dispatch cost; a hot dispatcher is a symptom until its exit classes and dirty-TLB work are measured.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `accel/tcg/cpu-exec.c` | +215/-4 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |
| `accel/tcg/cputlb.c` | +23/-1 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |
| `accel/tcg/tb-maint.c` | +18/-0 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |
| `include/exec/cause-counters.h` | +103/-0 | Implementation/build/configuration path changed by this PR. |
| `system/physmem.c` | +9/-0 | Implementation/build/configuration path changed by this PR. |
| `target/i386/tcg/cc_helper.c` | +8/-0 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |
| `target/i386/tcg/fpu_helper.c` | +6/-0 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest x86 code] --> B[Translation block execution] --> C[Exit / lookup / helper boundary] --> D[Continue guest execution]
    end
    subgraph PR_54[PR #54]
        E[Guest x86 code] --> F[PR #54 TCG rule / attribution] --> G[Validated chain or measured exit] --> H[Continue guest execution]
    end
```

## What changed

Add diagnostic counters and periodic sampling for named TCG return paths. - Publish counter accounting, overflow checks, and source-pinned capture results. - Keep all diagnostic instrumentation out of the proposed production tree. Main code path: Diagnostic TCG return and dirty-TLB instrumentation in the seven changed files Commits: PR commit list

## Result

Closed diagnostic/negative branch that established attribution data rather than a shippable CPU optimization.

## Lesson learned

Attribute why TCG returns to the dispatcher before attempting to reduce dispatch cost; a hot dispatcher is a symptom until its exit classes and dirty-TLB work are measured.

## Avoid repeating

Do not optimize TB lookup/dispatch from aggregate samples alone. Preserve exit/scan attribution so guest behavior, invalidation, interrupts, and helpers are not conflated.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/blob/f7ed2618bed5c9f9699ad59d7c1600df507e47e0/docs/evidence/main-cause-return-20260909/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/main-apu-load-20260909/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/performance-investigation-index.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/bdd9effed6dc4cc30677c3d88d09b27e7b5b597c/docs/pr-metrics-20260909/data/xemu-54.json
- https://github.com/Mainkill1/xemu-perf-tests/blob/f7ed2618bed5c9f9699ad59d7c1600df507e47e0/docs/evidence/sti-shadow-entry-20260909/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/main-vulkan-profile-20260909/REPORT.md
- `docs/evidence/main-cause-return-20260909/REPORT.md`
- `docs/evidence/main-apu-load-20260909/REPORT.md`
- `docs/evidence/sti-shadow-entry-20260909/REPORT.md`
- `docs/evidence/main-vulkan-profile-20260909/REPORT.md`

## Related architecture

- [[CPU-and-vCPU-Execution]]

**Related PRs referenced by this PR:**
- [PR #55](https://github.com/Mainkill1/xemu/pull/55)
- [PR #57](https://github.com/Mainkill1/xemu/pull/57)
- [PR #53](https://github.com/Mainkill1/xemu/pull/53)
