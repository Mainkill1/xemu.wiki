# PR #124 — Vulkan: revalidate texture DMA sources before clean reuse

> **State:** Merged
> **Reviewed head:** 56fc0b91d40165783a9257285112acd48db06b80
> **Role:** Supporting implementation/test history. The primary technical reference is [Hot-Path-Vulkan-Clean-Texture-Stages](Hot-Path-Vulkan-Clean-Texture-Stages).

## Why it mattered

Stable guest handle identity is not stable source identity. Re-resolve indirect DMA and palette sources before a clean reuse shortcut.

## Processing difference

~~~mermaid
flowchart LR
    A["Before: A same-handle RAMIN rewrite could leave a cached texture bound to old physical bytes."] --> B["PR #124"]
    B --> C["After: Resolve texture and palette sources before accepting all-clean reuse."]
~~~

## Durable lesson

Stable guest handle identity is not stable source identity. Re-resolve indirect DMA and palette sources before a clean reuse shortcut.

## Avoid repeating

- Do not infer correctness or cost from labels such as clean, finish, same handle, or disabled.
- Preserve the ownership, range, publication, retry, identity, or progress contract exposed by the PR.
- Keep focused correctness evidence separate from broad throughput claims.
- Re-run the relevant negative control when moving the mechanism to another renderer or subsystem.

## Evidence pointer

- [PR #124](https://github.com/Mainkill1/xemu/pull/124)
- Reviewed head: 56fc0b91d40165783a9257285112acd48db06b80
- Primary technical reference: [Hot-Path-Vulkan-Clean-Texture-Stages](Hot-Path-Vulkan-Clean-Texture-Stages)

## Architecture

This page records what the PR taught us. Current design, source status, future experiments, and acceptance rules belong on the linked technical reference page.
