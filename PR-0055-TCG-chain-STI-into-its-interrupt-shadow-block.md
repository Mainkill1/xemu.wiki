# PR #55 — TCG: chain STI into its interrupt-shadow block

[PR #55](https://github.com/Mainkill1/xemu/pull/55)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `1a73c5bce07be278c2aedb298caedbfd85f32aa0` (`research/sti-shadow-entry`)
- **Reviewed head:** `1a73c5bce07be278c2aedb298caedbfd85f32aa0`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `bd1fecb93353272dda2a810991e28945de35b665`
- **Subsystem:** CPU / TCG

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** TCG: chain STI into its interrupt-shadow block
- **Why it was attempted:** Observed problem: STI's interrupt shadow causes two dispatcher transitions around the following instruction even though interrupt delivery must wait until that instruction completes. Profiling evidence: Diagnostic 54 found the STI/shadow pair in more than 99% of periodic NULL-return samples. This is frequency attribution rather than exclusive CPU time. Suspected cause: STI returns to the dispatcher before executing the translated block that carries the co…
- **Current/final result:** Closed negative experiment: the attempted STI chaining route was not accepted as a safe production optimization.
- **Lesson:** Reducing TCG exits around STI is only valid if x86 interrupt-shadow semantics remain exact; fewer dispatcher returns are not automatically a safe CPU optimization.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `target/i386/tcg/emit.c.inc` | +1/-1 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |
| `target/i386/tcg/translate.c` | +11/-2 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest x86 code] --> B[Translation block execution] --> C[Exit / lookup / helper boundary] --> D[Continue guest execution]
    end
    subgraph PR_55[PR #55]
        E[Guest x86 code] --> F[PR #55 TCG rule / attribution] --> G[Validated chain or measured exit] --> H[Continue guest execution]
    end
```

## What changed

Add the safe dynamic lookup/chaining path for STI. - Preserve the post-shadow dispatcher return and existing special-case guards. - Change two files with 12 additions and 3 deletions. - Add no diagnostic counters, timer changes, guest-address conditions, or unrelated optimizations. Main code path: TCG x86 STI translation and interrupt-shadow dispatch Commits: PR commit list

## Result

Closed negative experiment: the attempted STI chaining route was not accepted as a safe production optimization.

## Lesson learned

Reducing TCG exits around STI is only valid if x86 interrupt-shadow semantics remain exact; fewer dispatcher returns are not automatically a safe CPU optimization.

## Avoid repeating

Do not chain across an interrupt-visibility boundary merely because it benchmarks faster. Prove interrupt delivery remains architecturally legal first.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/sti-shadow-entry-20260909/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/main-apu-load-20260909/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/sti-shadow-entry-20260909/comparison.json
- https://github.com/Mainkill1/xemu-perf-tests/blob/f7ed2618bed5c9f9699ad59d7c1600df507e47e0/docs/evidence/main-cause-return-20260909/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/performance-investigation-index.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/sti-shadow-entry-20260909/manifest.json
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/sti-shadow-entry-20260909/vulkan-run.json
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/sti-shadow-entry-20260909/opengl-run.json
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/main-cause-return-20260909/REPORT.md
- `docs/evidence/sti-shadow-entry-20260909/REPORT.md`
- `docs/evidence/main-apu-load-20260909/REPORT.md`
- `docs/evidence/sti-shadow-entry-20260909/comparison.json`
- `docs/evidence/main-cause-return-20260909/REPORT.md`
- `docs/evidence/sti-shadow-entry-20260909/manifest.json`
- `docs/evidence/sti-shadow-entry-20260909/vulkan-run.json`
- `docs/evidence/sti-shadow-entry-20260909/opengl-run.json`

## Related architecture

- [[CPU-and-vCPU-Execution]]

**Related PRs referenced by this PR:**
- [PR #54](https://github.com/Mainkill1/xemu/pull/54)
