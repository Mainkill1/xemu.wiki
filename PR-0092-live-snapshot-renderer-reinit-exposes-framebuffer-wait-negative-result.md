# PR #92 — research: live snapshot renderer reinit exposes framebuffer wait (negative result)

[PR #92](https://github.com/Mainkill1/xemu/pull/92)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `3e658fced88117f871a3bf7275bcb33cbb5ceeb1` (`research/snapshot-renderer-reinit`)
- **Reviewed head:** `3e658fced88117f871a3bf7275bcb33cbb5ceeb1`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `9148241de690617ac0a21a26b41858585c1e3cab`
- **Subsystem:** Snapshot / lifecycle

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** live snapshot renderer reinit exposes framebuffer wait (negative result)
- **Why it was attempted:** This draft records an opt-in experiment to fully reinitialize the host renderer before a live snapshot restore replaces guest RAM. Do not merge it: the PGR2 live reload blocks in the existing renderer-switch wait for a UI-held framebuffer, and Morrowind still stops at its controller-reconnect overlay.
- **Current/final result:** Negative experiment: PGR2 live restore timed out waiting for `framebuffer_in_use`; Morrowind remained blocked by its controller-reconnect overlay. No valid performance win was established.
- **Lesson:** Live renderer reinitialization is coupled to UI/framebuffer ownership: the negative experiment blocked after renderer flush while waiting on a UI-held framebuffer. A future reset path needs an explicit framebuffer release contract before teardown.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/nv2a.c` | +23/-0 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/pgraph.c` | +27/-0 | Shared PGRAPH guest-state/method handling and renderer boundary. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[VM save / live restore] --> B[Workers/UI/renderer still own host state] --> C[Serialize or replace guest state] --> D[Resume / teardown risk]
    end
    subgraph PR_92[PR #92]
        E[VM save / live restore] --> F[PR #92 ownership experiment] --> G[Quiesce/release required owners] --> H[Resume safely or expose blocker]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “live snapshot renderer reinit exposes framebuffer wait (negative result)”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Negative experiment: PGR2 live restore timed out waiting for `framebuffer_in_use`; Morrowind remained blocked by its controller-reconnect overlay. No valid performance win was established.

## Lesson learned

Live renderer reinitialization is coupled to UI/framebuffer ownership: the negative experiment blocked after renderer flush while waiting on a UI-held framebuffer. A future reset path needs an explicit framebuffer release contract before teardown.

## Avoid repeating

Do not retry full live renderer reset as an isolated renderer change. First provide and validate a UI/framebuffer release handshake; startup `-loadvm` does not exercise the same live-restore path.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/blob/7fb0e10f66303e264526e5ad3caf5204806bf3d9/docs/evidence/snapshot-renderer-reinit-20260913/REPORT.md
- `docs/evidence/snapshot-renderer-reinit-20260913/REPORT.md`

## Related architecture

- [[System-Architecture]]
