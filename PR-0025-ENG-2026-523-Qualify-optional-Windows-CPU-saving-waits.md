# PR #25 — ENG-2026-523: Qualify optional Windows CPU-saving waits on S

[PR #25](https://github.com/Mainkill1/xemu/pull/25)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `a2a444a85f29dab215bbd646ce1a32a690a9fd1b` (`validate/eng-2026-523-wait-xiso-markers`)
- **Reviewed head:** `a2a444a85f29dab215bbd646ce1a32a690a9fd1b`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `integration/eng-2026-523-stable-next-acceptance` at `208e4596832a1f949bd63822d5ddd962c4575067`
- **Subsystem:** Timing / host waits

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-523: Qualify optional Windows CPU-saving waits on S
- **Why it was attempted:** Observed problem: Windows sub-millisecond waits can consume avoidable host CPU while waiting for an event or timeout. Profiling evidence: Historical same-build XISO CPU: Vulkan 17.486% Off to 13.056% On; OpenGL 16.486% Off to 10.970% On. Current-cycle profile: not run. Suspected cause: The compatibility path can repeatedly consume CPU during short wait deadlines. Why this is worth investigating: The path runs across workloads; a user-selectable reduction…
- **Current/final result:** Closed negative qualification: optional CPU-saving waits did not establish a sufficiently broad benefit for acceptance.
- **Lesson:** Windows CPU-saving waits must be judged on host CPU, guest cadence, tails, and wake correctness together; lower CPU consumption alone is not a performance acceptance result.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `config_spec.yml` | +5/-0 | User-facing configuration/toggle schema for the behavior. |
| `include/qemu/timer.h` | +4/-0 | QEMU timer, deadline, or wakeup infrastructure. |
| `scripts/performance/export-retail-cpu.ps1` | +67/-0 | Performance capture/processing automation used by qualification. |
| `scripts/performance/run-suite-with-tweaks.py` | +65/-0 | Performance capture/processing automation used by qualification. |
| `scripts/performance/verify-cpu-wait-config.py` | +42/-0 | Performance capture/processing automation used by qualification. |
| `tests/unit/meson.build` | +6/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-cpu-wait-config-receipt.py` | +25/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-lab-cpu-wait-config.py` | +49/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-qemu-poll-faults.py` | +130/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-qemu-poll-ready.py` | +81/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-qemu-poll.c` | +317/-0 | Focused/regression validation for the implementation contract. |
| `ui/xemu.c` | +2/-0 | User-facing control or presentation integration. |
| `ui/xui/menubar.cc` | +17/-0 | User-facing control or presentation integration. |
| `util/qemu-timer.c` | +212/-2 | QEMU timer, deadline, or wakeup infrastructure. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest/device timing state] --> B[Compute deadline] --> C[Host timer/poll wait] --> D[Callback / guest progress]
    end
    subgraph PR_25[PR #25]
        E[Guest/device timing state] --> F[PR #25 timing rule / attribution] --> G[Qualified deadline/wait decision] --> H[Callback / guest progress]
    end
```

## What changed

Add the Windows-only Reduce CPU usage while waiting setting, default Off. - Use a persistent high-resolution timer with original event handles. - Preserve failure backoff, Linux polling, and emulated device-timer behavior. Main code path: Windows short-wait polling and settings/configuration wiring. Commits: 25

## Result

Closed negative qualification: optional CPU-saving waits did not establish a sufficiently broad benefit for acceptance.

## Lesson learned

Windows CPU-saving waits must be judged on host CPU, guest cadence, tails, and wake correctness together; lower CPU consumption alone is not a performance acceptance result.

## Avoid repeating

Do not accept a wait strategy because Task Manager CPU drops. Require matched retail progress plus p95/p99/max and correctness evidence.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `docs/performance/windows-short-wait/`
- `docs/performance/windows-short-wait/lag-toggle/`
- `docs/performance/windows-short-wait/marker-opengl/`
- `docs/performance/windows-short-wait/marker-vulkan/`
- `docs/performance/windows-short-wait/profile-repair/`
- `docs/performance/windows-short-wait/retail-end-followup/`
- `docs/performance/windows-short-wait/retail-toggle/`
- `docs/performance/windows-short-wait/toggle-opengl/`
- `docs/performance/windows-short-wait/toggle-vulkan/`
- https://github.com/Mainkill1/xemu-perf-tests/blob/bdd9effed6dc4cc30677c3d88d09b27e7b5b597c/docs/pr-metrics-20260909/data/xemu-25.json
- https://github.com/Mainkill1/xemu-perf-tests/tree/bdd9effed6dc4cc30677c3d88d09b27e7b5b597c/docs/pr-metrics-20260909

## Related architecture

- [[Timing-Clocks-and-Timers]]

**Related PRs referenced by this PR:**
- [PR #37](https://github.com/Mainkill1/xemu/pull/37)
