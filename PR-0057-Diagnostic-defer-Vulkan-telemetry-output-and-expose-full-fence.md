# PR #57 — Diagnostic: defer Vulkan telemetry output and expose full fence timing

[PR #57](https://github.com/Mainkill1/xemu/pull/57)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `3db2bbfecd5153bb6841599d66bb24de731e12b7` (`research/vk-wait-attribution`)
- **Reviewed head:** `3db2bbfecd5153bb6841599d66bb24de731e12b7`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `bd1fecb93353272dda2a810991e28945de35b665`
- **Subsystem:** Vulkan instrumentation / synchronization

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** Diagnostic: defer Vulkan telemetry output and expose full fence timing
- **Why it was attempted:** Observed problem: Vulkan frequently drains its command buffer and waits, but the existing shared capacity label could not distinguish descriptor-set exhaustion from uniform-buffer exhaustion or measure every finish wait. Profiling evidence: An earlier unmodified-main trace showed substantial PFIFO waiting. It could not identify which resource triggered the capacity branch. This exact diagnostic later observed 665 capacity-labelled calls and 9.071841 secon…
- **Current/final result:** Closed negative/diagnostic: the branch identified the next experiment but did not establish removable wait time or a performance win.
- **Lesson:** Deferring telemetry output and exposing full-fence timing can separate instrumentation overhead from the actual synchronization dependency, but diagnostic attribution is not itself removable wait time.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/perf.c` | +218/-76 | Diagnostic counters/tracing used to attribute the changed path. |
| `hw/xbox/nv2a/pgraph/vk/renderer.c` | +1/-2 | Renderer lifecycle, pending work, synchronization, or teardown ownership. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +46/-0 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/vk/shaders.c` | +2/-0 | Vulkan shader binding/module caches, descriptors, hybrid routing, and publication. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Vulkan instrumentation / synchronization input] --> B[Existing path] --> C[Observed limitation/cost] --> D[Guest-visible result]
    end
    subgraph PR_57[PR #57]
        E[Vulkan instrumentation / synchronization input] --> F[PR #57 change/measurement] --> G[Qualified behavior] --> H[Guest-visible result]
    end
```

## What changed

Add descriptor-only, uniform-only, and simultaneous counters at the existing capacity check. - Keep other capacity producers separately classified. - Add optional full timing for actual finish submissions and single-time waits. - Retain up to 8,192 schema-6 frame records. - Emit deferred output from the producer-quiesced pre-shutdown boundary. - Leave capacity, finish calls, fence handling, guest behavior, and default-disabled behavior unchanged. Release-mode gate: There is no telemetry-specific compile-time Release guard. The Windows Vulkan build includes perf.c . Runtime telemetry stays off unless XEMU VK PERF LOG is nonempty and opens suc…

## Result

Closed negative/diagnostic: the branch identified the next experiment but did not establish removable wait time or a performance win.

## Lesson learned

Deferring telemetry output and exposing full-fence timing can separate instrumentation overhead from the actual synchronization dependency, but diagnostic attribution is not itself removable wait time.

## Avoid repeating

Do not turn measured fence duration or reduced telemetry overhead into a speedup claim; confirm any production change in a normal build.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/issues/8
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/vk-capacity-20260909/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/main-apu-load-20260909/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/vk-wait-attribution-20260909/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/evidence/vk-wait-attribution-20260909/repaired/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/393b299dc5db323c5026baa5cda4d04c76b914a0/docs/performance-investigation-index.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/bdd9effed6dc4cc30677c3d88d09b27e7b5b597c/docs/pr-metrics-20260909/data/xemu-57.json
- https://github.com/Mainkill1/xemu-perf-tests/pull/9
- `docs/evidence/vk-capacity-20260909/REPORT.md`
- `docs/evidence/main-apu-load-20260909/REPORT.md`
- `docs/evidence/vk-wait-attribution-20260909/REPORT.md`
- `docs/evidence/vk-wait-attribution-20260909/repaired/REPORT.md`

## Related architecture

- [[Vulkan-Performance]]
- [[Vulkan Renderer|Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #8](https://github.com/Mainkill1/xemu/pull/8)
- [PR #58](https://github.com/Mainkill1/xemu/pull/58)
