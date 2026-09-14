# PR #11 — Vulkan: propagate preparation failures without losing retry state

[PR #11](https://github.com/Mainkill1/xemu/pull/11)

## Status

- **GitHub state:** Merged
- **Disposition at review:** Merged
- **Current head at review:** `19944268d97ecd92f2dcd820d6e151107833795b` (`feature/eng-2026-489-s-bounded-vulkan-scratch-u0400e31f`)
- **Reviewed head:** `19944268d97ecd92f2dcd820d6e151107833795b`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `c5a598a0ea42f96ea3c460321d31bdb8916328ed`
- **Subsystem:** Vulkan failure handling

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** Vulkan: propagate preparation failures without losing retry state
- **Why it was attempted:** Observed problem: A Vulkan surface readback or texture upload can fail after preparation has partially started. If that failure is not carried through to the consuming operation, xemu can continue with stale VRAM, discard GPU-authoritative contents, advance draw bookkeeping, or lose retry state. Profiling evidence: This is primarily a correctness/failure-contract repair. The performance question is whether additional result propagation, ownership checks,…
- **Current/final result:** Merged: failpoint/failure-state coverage, Vulkan validation, and normal-path overhead gates passed for transactional preparation failure handling.
- **Lesson:** Preparation failures must propagate without clearing the dirty/retry state needed to attempt the resource again; partial surface/texture preparation must fail transactionally.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/blit.c` | +9/-2 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/vk/display.c` | +6/-1 | Display output ownership, reuse, or presentation transport. |
| `hw/xbox/nv2a/pgraph/vk/draw.c` | +48/-14 | Vulkan draw preparation/recording and the PR hot-path decision. |
| `hw/xbox/nv2a/pgraph/vk/failpoint.c` | +135/-0 | Failure injection/state contract used to prove transactional retry behavior. |
| `hw/xbox/nv2a/pgraph/vk/failpoint.h` | +44/-0 | Failure injection/state contract used to prove transactional retry behavior. |
| `hw/xbox/nv2a/pgraph/vk/failure-state.h` | +105/-0 | Failure injection/state contract used to prove transactional retry behavior. |
| `hw/xbox/nv2a/pgraph/vk/meson.build` | +1/-0 | Build registration for new/changed implementation or test units. |
| `hw/xbox/nv2a/pgraph/vk/renderer.c` | +8/-1 | Renderer lifecycle, pending work, synchronization, or teardown ownership. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +7/-5 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/vk/surface.c` | +185/-57 | Surface ownership, overlap, readback, upload, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/texture.c` | +80/-30 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/vertex.c` | +11/-1 | Vertex range calculation, upload, storage, or command-buffer lifetime path. |
| `tests/unit/meson.build` | +7/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-failpoint.c` | +96/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-failure-state.c` | +171/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Prepare Vulkan resource] --> B[Partial mutation] --> C[Failure] --> D[Retry/dirty state at risk]
    end
    subgraph PR_11[PR #11]
        E[Prepare Vulkan resource] --> F[PR #11 transactional failure rule] --> G[Propagate failure + preserve retry state] --> H[Retry safely]
    end
```

## What changed

Propagate surface map/download/invalidate results through all affected consumers. - Serialize late waiter enrollment and retain batch failure outcome. - Stop CPU/invalidation/eviction/blit/vertex/display consumers when required preparation fails. - Preserve persistent BUFFER TEXTURE STAGING and restore reservation state on failed flush. - Preserve prior texture hash and dirty/retry state after failed initial or cached upload. - Carry texture preparation status through binding → pipeline → pre-draw → draw-end so the consuming draw is skipped. - Add ownership-aware cleanup and compile-time diagnostic failpoints with focused unit coverage. Main…

## Result

Merged: failpoint/failure-state coverage, Vulkan validation, and normal-path overhead gates passed for transactional preparation failure handling.

## Lesson learned

Preparation failures must propagate without clearing the dirty/retry state needed to attempt the resource again; partial surface/texture preparation must fail transactionally.

## Avoid repeating

Do not suppress a failed draw/resource update after partially mutating preparation state, and do not attribute large retail swings to the patch when unchanged binaries reproduce them in the same session.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/tree/main/docs/evidence/pr11-current-main-20260910
- https://github.com/Mainkill1/xemu-perf-tests/pull/19
- https://github.com/Mainkill1/xemu-perf-tests/pull/20
- `docs/evidence/pr11-current-main-20260910`

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #6](https://github.com/Mainkill1/xemu/pull/6)
