# PR #53 — APU: quiesce DSP safely before snapshot load on main

[PR #53](https://github.com/Mainkill1/xemu/pull/53)

## Status

- **GitHub state:** Merged
- **Disposition at review:** Merged
- **Current head at review:** `c17591d59c270b352b72e648f5ed65e4b2a3e77e` (`fix/main-apu-snapshot-load`)
- **Reviewed head:** `c17591d59c270b352b72e648f5ed65e4b2a3e77e`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `586de4f32c11001c0abe072c3530236f1571b372`
- **Subsystem:** Snapshot / MCPX APU

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** APU: quiesce DSP safely before snapshot load on main
- **Why it was attempted:** Observed problem: Loading the retained Morrowind snapshot could abort in read memory p() because the APU frame thread remained active while VMState restored DSP program memory, allowing a program word with a nonzero upper byte to be observed. Profiling evidence: The retained main-equivalent OpenGL baseline reproduces the assertion before the workload reaches readiness. This is a synchronization correctness failure rather than a sampled performance bottlen…
- **Current/final result:** Merged correctness fix: APU/DSP execution is explicitly quiesced around snapshot load and restored state synchronization.
- **Lesson:** Snapshot load must quiesce the APU frame/DSP thread before VMState overwrites DSP state, with lock ordering that avoids a BQL/APU deadlock; resume only after restored state is synchronized.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/mcpx/apu/apu.c` | +19/-0 | MCPX APU worker, DSP/IRQ ownership, reset, and VMState lifecycle. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[VM save / live restore] --> B[Workers/UI/renderer still own host state] --> C[Serialize or replace guest state] --> D[Resume / teardown risk]
    end
    subgraph PR_53[PR #53]
        E[VM save / live restore] --> F[PR #53 ownership experiment] --> G[Quiesce/release required owners] --> H[Resume safely or expose blocker]
    end
```

## What changed

Quiesce the APU frame thread in mcpx apu pre load() . - Release the BQL before waiting for thread idle. - Keep the frame thread paused through VMState restoration. - Reuse the existing running-state callback to synchronize and resume. Main code path: hw/xbox/mcpx/apu/apu.c Commits: c17591d59c270b352b72e648f5ed65e4b2a3e77e ; merged as bd1fecb93353272dda2a810991e28945de35b665

## Result

Merged correctness fix: APU/DSP execution is explicitly quiesced around snapshot load and restored state synchronization.

## Lesson learned

Snapshot load must quiesce the APU frame/DSP thread before VMState overwrites DSP state, with lock ordering that avoids a BQL/APU deadlock; resume only after restored state is synchronized.

## Avoid repeating

Do not rely on a preceding run-state notification to stop the APU, and do not hold the BQL while waiting for the APU worker to become idle.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/blob/cf2bdf1421f33e1cf2d558882d25f28037e205d3/docs/evidence/main-apu-load-20260909/REPORT.md
- `docs/evidence/main-apu-load-20260909/REPORT.md`

## Related architecture

- [[MCPX-APU-and-Audio]]
