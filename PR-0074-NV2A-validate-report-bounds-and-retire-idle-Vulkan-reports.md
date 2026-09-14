# PR #74 — NV2A: validate report bounds and retire idle Vulkan reports

[PR #74](https://github.com/Mainkill1/xemu/pull/74)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / superseded
- **Current head at review:** `e1ec62ede550b7ab7fdf92f1d866e8747703fd0e` (`fix/pgraph-report-bounds-progress`)
- **Reviewed head:** `e1ec62ede550b7ab7fdf92f1d866e8747703fd0e`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `e18ba8d6274cf227cc9e5ae1b5684f28ed911a99`
- **Subsystem:** NV2A reports / synchronization

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** NV2A: validate report bounds and retire idle Vulkan reports
- **Why it was attempted:** Observed problem: Existing native OpenGL evidence changes the invalid A1 report's canaries. Vulkan instead leaves a later valid B0 report unpublished with A canaries intact. B is a separate buffer; a valid zero-valued B0 is not evidence of adjacent-memory corruption. Profiling evidence: These are correctness failures, documented in issue 60. Their timeout durations are not throughput measurements. Suspected cause: The shared writer checks only the startin…
- **Current/final result:** Closed/HOLD: targeted report tests passed, but the matched OpenGL control produced an adverse ~88 ms maximum versus ~43.5 ms on previous main.
- **Lesson:** Report writes need shared bounds validation before backend serialization, and Vulkan report retirement must preserve guest-visible completion ordering; targeted correctness alone is not enough when cross-backend tail behavior regresses.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/meson.build` | +1/-0 | Build registration for new/changed implementation or test units. |
| `hw/xbox/nv2a/pgraph/pgraph.c` | +28/-11 | Shared PGRAPH guest-state/method handling and renderer boundary. |
| `hw/xbox/nv2a/pgraph/reports.c` | +43/-0 | NV2A report/query bounds, queueing, retirement, or guest-memory publication. |
| `hw/xbox/nv2a/pgraph/reports.h` | +19/-0 | NV2A report/query bounds, queueing, retirement, or guest-memory publication. |
| `hw/xbox/nv2a/pgraph/vk/reports.c` | +2/-2 | NV2A report/query bounds, queueing, retirement, or guest-memory publication. |
| `tests/unit/meson.build` | +71/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-pgraph-report-wrapper.c` | +118/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-pgraph-reports.c` | +284/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-pgraph-vk-reports.c` | +556/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/xbox-nv2a-report-test-shim.h` | +17/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/xbox-pgraph-report-test-support.c` | +80/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/xbox-pgraph-report-test-support.h` | +23/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest report / DMA request] --> B[Map and validate target] --> C[Queue/write completion] --> D[Guest observes result]
    end
    subgraph PR_74[PR #74]
        E[Guest report / DMA request] --> F[PR #74 bounded rule] --> G[Valid path or explicit reject] --> H[Guest observes result]
    end
```

## What changed

pgraph.c : local descriptor preflight, decode once, complete destination check and diagnosed rejection. - Shared reports.c / reports.h : checked production serializer used by the renderer wrapper and owned-buffer tests. - vk/reports.c : direct idle/nonempty condition; existing finish/drain behavior retained. - Meson registration: 16 serializer cases, two guarded wrapper cases and six real-path Vulkan cases; test-only device-registration isolation and owned heap fixtures. Commits: bounds fade27d5fc , idle retirement 9d06e4b4bf , serialization/test-seam review correction 05c149635b839e09bbe1c457f26f55ca4ad5be8b . The final diff removes the pre…

## Result

Closed/HOLD: targeted report tests passed, but the matched OpenGL control produced an adverse ~88 ms maximum versus ~43.5 ms on previous main.

## Lesson learned

Report writes need shared bounds validation before backend serialization, and Vulkan report retirement must preserve guest-visible completion ordering; targeted correctness alone is not enough when cross-backend tail behavior regresses.

## Avoid repeating

Do not merge report retirement based only on synthetic/targeted tests. Keep bounds common to both backends and require matched tail qualification, including OpenGL controls.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/pull/28
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr74-report-bounds/docs/evidence/pr74-report-bounds-20260910/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/releases/tag/suite-fe8dc57d-20260911
- https://github.com/Mainkill1/xemu-perf-tests/blob/95160244c743894279d07a0494598940ae0777d4/docs/evidence/pr74-report-bounds-20260910/targeted-tests.md
- `docs/evidence/pr74-report-bounds-20260910/REPORT.md`
- `docs/evidence/pr74-report-bounds-20260910/targeted-tests.md`

## Related architecture

- [[NV2A-Graphics-Architecture]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]
