# PR #24 — ENG-2026-523: Test interruptible Windows deadline waits

[PR #24](https://github.com/Mainkill1/xemu/pull/24)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `172c4bd80a2e4583e39b83190a4a6807d8ab9115` (`research/eng-2026-523-win-highres-wait`)
- **Reviewed head:** `172c4bd80a2e4583e39b83190a4a6807d8ab9115`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `research/eng-2026-523-pgr2-deadline-owner-attribution` at `e4874c74ccf9b7aa40450a38f9bf86642caabd18`
- **Subsystem:** Timing / host waits

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-523: Test interruptible Windows deadline waits
- **Why it was attempted:** Current status: held; qualification incomplete. Research head is 172c4bd80a2e4583e39b83190a4a6807d8ab9115 (periodic profiling-output repair; native verification pending). The repeated Morrowind on/off/on experiment identified research profiling as the trigger for its periodic stalls.
- **Current/final result:** Closed unmerged experiment: diagnostic totals moved slightly in opposite directions across Vulkan/OpenGL and no general speedup was established.
- **Lesson:** Interruptible Windows deadline waits can change scheduler behavior, but small mixed renderer deltas need repeated cross-renderer evidence before adoption.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `include/qemu/timer.h` | +2/-0 | QEMU timer, deadline, or wakeup infrastructure. |
| `tests/unit/meson.build` | +6/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-poll-profile-output.py` | +65/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-qemu-poll-faults.py` | +130/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-qemu-poll.c` | +315/-0 | Focused/regression validation for the implementation contract. |
| `util/async.c` | +28/-8 | Implementation/build/configuration path changed by this PR. |
| `util/qemu-timer.c` | +264/-17 | QEMU timer, deadline, or wakeup infrastructure. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest/device timing state] --> B[Compute deadline] --> C[Host timer/poll wait] --> D[Callback / guest progress]
    end
    subgraph PR_24[PR #24]
        E[Guest/device timing state] --> F[PR #24 timing rule / attribution] --> G[Qualified deadline/wait decision] --> H[Callback / guest progress]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “ENG-2026-523: Test interruptible Windows deadline waits”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Closed unmerged experiment: diagnostic totals moved slightly in opposite directions across Vulkan/OpenGL and no general speedup was established.

## Lesson learned

Interruptible Windows deadline waits can change scheduler behavior, but small mixed renderer deltas need repeated cross-renderer evidence before adoption.

## Avoid repeating

Do not promote a single ±1% pair into a general XISO speedup or ignore wake/cancellation correctness.

## Docs / evidence

No dedicated docs/evidence path was identified from the PR file list or PR body. Use the linked PR discussion and commit history as the primary record.

## Related architecture

- [[Timing-Clocks-and-Timers]]

**Related PRs referenced by this PR:**
- [PR #23](https://github.com/Mainkill1/xemu/pull/23)
