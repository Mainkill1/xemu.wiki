# PR #120 — Merge upstream through f9b14039 with guarded DXGI presentation

> **State:** Merged
> **Reviewed head:** aa70da7ccb13bd4fc66827cc9797ae71d22a40f9
> **Role:** Supporting implementation/test history. The primary technical reference is [Performance-Methodology](Performance-Methodology).

## Why it mattered

Optional host integrations must have a truly inactive path. Initialization/fallback work can regress performance even when the feature is effectively unused; gate setup on effective use and back off after failure.

## Processing difference

~~~mermaid
flowchart LR
    A["Before: VSync-off run could still attempt DXGI/D3D interop initialization, fail, then fall back to SDL."] --> B["PR #120"]
    B --> C["After: DXGI initializes only when VSync requires it, handles runtime transitions, and avoids per-frame retry after failure."]
~~~

## Durable lesson

Optional host integrations must have a truly inactive path. Initialization/fallback work can regress performance even when the feature is effectively unused; gate setup on effective use and back off after failure.

## Avoid repeating

- Do not infer correctness or cost from labels such as clean, finish, same handle, or disabled.
- Preserve the ownership, range, publication, retry, identity, or progress contract exposed by the PR.
- Keep focused correctness evidence separate from broad throughput claims.
- Re-run the relevant negative control when moving the mechanism to another renderer or subsystem.

## Evidence pointer

- [PR #120](https://github.com/Mainkill1/xemu/pull/120)
- Reviewed head: aa70da7ccb13bd4fc66827cc9797ae71d22a40f9
- Primary technical reference: [Performance-Methodology](Performance-Methodology)

## Architecture

This page records what the PR taught us. Current design, source status, future experiments, and acceptance rules belong on the linked technical reference page.
