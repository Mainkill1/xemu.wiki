# PR #87 — Vulkan: avoid vertex-copy pass breaks on fresh pages

[PR #87](https://github.com/Mainkill1/xemu/pull/87)

## Status

- **GitHub state:** Open draft
- **Disposition at review:** Negative / HOLD
- **Current head at review:** `1d4524a6df0fac5822c7c8d0393a4ef5f6f16d6a` (`feature/vulkan-vertex-fresh-page-direct`)
- **Reviewed head:** `1d4524a6df0fac5822c7c8d0393a4ef5f6f16d6a`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `fix/vulkan-vertex-surface-freshness` at `0883fb63009c6cc804681cbdb39e4454b44d8456`
- **Subsystem:** Vulkan memory / synchronization

**Review freshness:** current at the reviewed head. Before acting on this open/draft PR, compare the live GitHub head with **Reviewed head** below. If it differs, treat implementation details, file impact, flow, and result qualification as stale until re-reviewed. The historical lesson remains valid unless newer evidence explicitly overturns it.

## At a glance

- **What it changes:** Vulkan: avoid vertex-copy pass breaks on fresh pages
- **Why it was attempted:** New inherited-path control: the focused GPU-surface-to-vertex oracle fails on main Vulkan and passes on parent 85; exact results. This PR retains 85’s readback-order repair. The 162-record candidate image has not completed a full suite, and this does not resolve this PR’s adverse PGR2 snapshot p99.
- **Current/final result:** Draft/HOLD: some Morrowind cells benefit, while matched PGR2 p99 remained adverse; correctness and workload-specific lifetime qualification remain required.
- **Lesson:** A direct mapped vertex-RAM write is safe during an active Vulkan batch only when no earlier recorded draw has consumed the overwritten page; otherwise preserve ordered staging/barriers. Tracking cost is highly workload-dependent.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/buffer.c` | +11/-0 | Vulkan transient/staging/storage allocation and lifetime. |
| `hw/xbox/nv2a/pgraph/vk/draw.c` | +58/-1 | Vulkan draw preparation/recording and the PR hot-path decision. |
| `hw/xbox/nv2a/pgraph/vk/perf.c` | +16/-2 | Diagnostic counters/tracing used to attribute the changed path. |
| `hw/xbox/nv2a/pgraph/vk/renderer.c` | +4/-2 | Renderer lifecycle, pending work, synchronization, or teardown ownership. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +13/-1 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/vk/vertex.c` | +10/-5 | Vertex range calculation, upload, storage, or command-buffer lifetime path. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest vertex bytes change] --> B[Resolve source/freshness] --> C[Upload/storage ordering] --> D[Draw]
    end
    subgraph PR_87[PR #87]
        E[Guest vertex bytes change] --> F[PR #87 lifetime/bounds rule] --> G[Qualified fast path or safe fallback] --> H[Draw]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “Vulkan: avoid vertex-copy pass breaks on fresh pages”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Draft/HOLD: some Morrowind cells benefit, while matched PGR2 p99 remained adverse; correctness and workload-specific lifetime qualification remain required.

## Lesson learned

A direct mapped vertex-RAM write is safe during an active Vulkan batch only when no earlier recorded draw has consumed the overwritten page; otherwise preserve ordered staging/barriers. Tracking cost is highly workload-dependent.

## Avoid repeating

Do not replace staged copies with `memcpy` globally, and do not leave expensive page-read tracking permanently enabled when a workload exposes almost no direct-write opportunity.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr89-vulkan-vertex-versions/docs/evidence/pr89-vertex-repair-20260912/SURFACE-VERTEX-ORACLE.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr89-vulkan-vertex-versions/docs/evidence/pr89-vertex-repair-20260912/IDLE-CLEAR.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr89-vulkan-vertex-versions/docs/evidence/pr89-vertex-repair-20260912/RECONCILED.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr89-vulkan-vertex-versions/docs/evidence/pr89-vertex-repair-20260912/PGR2-TAIL-DIAG.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr87-vertex-fresh-pages/docs/evidence/pr87-vertex-fresh-pages-20260912/results/morrowind-current-head-parent-60s-r3.json
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr87-vertex-fresh-pages/docs/evidence/pr87-vertex-fresh-pages-20260912/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr87-vertex-fresh-pages/docs/evidence/pr87-vertex-fresh-pages-20260912/REPORT.md#exact-current-head-160-record-full-xiso
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr87-vertex-fresh-pages/docs/evidence/pr87-vertex-fresh-pages-20260912/REPORT.md#exact-current-head-gpu-batch-timeline
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr87-vertex-fresh-pages/docs/evidence/pr87-vertex-fresh-pages-20260912/MORROWIND-DIAGNOSIS.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr87-vertex-fresh-pages/docs/evidence/pr87-vertex-fresh-pages-20260912/results/morrowind-pr87-report-address-match.json
- https://github.com/Mainkill1/xemu-perf-tests/blob/evidence/pr87-vertex-fresh-pages/docs/evidence/pr87-vertex-fresh-pages-20260912/REPORT.md#ordered-same-page-overwrite-oracle-on-the-current-head
- https://github.com/Mainkill1/xemu-perf-tests/pull/34
- https://github.com/Mainkill1/xemu-perf-tests/blob/891fd70/docs/evidence/pr87-vertex-fresh-pages-20260912/MORROWIND-DIAGNOSIS.md
- `docs/evidence/pr89-vertex-repair-20260912/SURFACE-VERTEX-ORACLE.md`
- `docs/evidence/pr89-vertex-repair-20260912/IDLE-CLEAR.md`
- `docs/evidence/pr89-vertex-repair-20260912/RECONCILED.md`

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #85](https://github.com/Mainkill1/xemu/pull/85)
