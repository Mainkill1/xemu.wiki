# PR #88 — Vulkan: reuse graphics command state across pass restarts

[PR #88](https://github.com/Mainkill1/xemu/pull/88)

## Status

- **GitHub state:** Open draft
- **Disposition at review:** Negative / HOLD
- **Current head at review:** `dbe0e6b318ceeaa59dd6aacf2b7114fc46f7780d` (`feature/vulkan-pass-state-reuse`)
- **Reviewed head:** `dbe0e6b318ceeaa59dd6aacf2b7114fc46f7780d`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `feature/vulkan-vertex-fresh-page-direct` at `3fa5a650e108c12d2106a43450f375fefb5ddf6e`
- **Subsystem:** Vulkan memory / synchronization

**Review freshness:** current at the reviewed head. Before acting on this open/draft PR, compare the live GitHub head with **Reviewed head** below. If it differs, treat implementation details, file impact, flow, and result qualification as stale until re-reviewed. The historical lesson remains valid unless newer evidence explicitly overturns it.

## At a glance

- **What it changes:** Vulkan: reuse graphics command state across pass restarts
- **Why it was attempted:** The exact- 87 Morrowind diagnostic counted 61,718 Vulkan render passes and 57,702 ordered vertex copies over 243 guest display writes. After a copy ended a pass, begin draw() rebound the same graphics pipeline and replayed viewport, scissor, and line width. This patch caches those emitted commands for the command buffer, reemitting them only after a command-buffer reset, pipeline/effective-value change, or partial-clear scissor override. Pipeline lifetime…
- **Current/final result:** HOLD/negative performance result: local command-state reuse did not establish a net retail improvement and produced adverse/mixed measurements.
- **Lesson:** Reducing Vulkan command-state replay after render-pass restarts is only useful if end-to-end guest progress improves; a local CPU command reduction can be offset by changed lifetime or synchronization elsewhere.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/buffer.c` | +11/-0 | Vulkan transient/staging/storage allocation and lifetime. |
| `hw/xbox/nv2a/pgraph/vk/draw-command-state.h` | +96/-0 | Cached Vulkan command-state identity and replay tracking. |
| `hw/xbox/nv2a/pgraph/vk/draw.c` | +86/-10 | Vulkan draw preparation/recording and the PR hot-path decision. |
| `hw/xbox/nv2a/pgraph/vk/perf.c` | +16/-2 | Diagnostic counters/tracing used to attribute the changed path. |
| `hw/xbox/nv2a/pgraph/vk/renderer.c` | +4/-2 | Renderer lifecycle, pending work, synchronization, or teardown ownership. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +15/-1 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/vk/vertex.c` | +10/-5 | Vertex range calculation, upload, storage, or command-buffer lifetime path. |
| `tests/unit/meson.build` | +1/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-draw-command-state.c` | +78/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Vulkan memory / synchronization input] --> B[Existing path] --> C[Observed limitation/cost] --> D[Guest-visible result]
    end
    subgraph PR_88[PR #88]
        E[Vulkan memory / synchronization input] --> F[PR #88 change/measurement] --> G[Qualified behavior] --> H[Guest-visible result]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “Vulkan: reuse graphics command state across pass restarts”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

HOLD/negative performance result: local command-state reuse did not establish a net retail improvement and produced adverse/mixed measurements.

## Lesson learned

Reducing Vulkan command-state replay after render-pass restarts is only useful if end-to-end guest progress improves; a local CPU command reduction can be offset by changed lifetime or synchronization elsewhere.

## Avoid repeating

Do not accept lower replay counts as a win without matched p95/p99/max and total CPU/GPU/wait evidence.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/pull/35
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr88-vulkan-pass-state/docs/evidence/pr88-vulkan-pass-state-20260912/results/xiso-parent-comparison.csv
- `docs/evidence/pr88-vulkan-pass-state-20260912/results/xiso-parent-comparison.csv`

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #87](https://github.com/Mainkill1/xemu/pull/87)
