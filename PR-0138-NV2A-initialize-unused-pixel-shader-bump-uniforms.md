# PR #138 — NV2A: initialize unused pixel-shader bump uniforms

> **State:** Merged
> **Reviewed head:** 0dc89c00cded21807f444e91034dd1afc8336fe5
> **Role:** Supporting implementation/test history. The primary technical reference is [Performance-Research-G01-Warm-Shader-Uniform-Work](Performance-Research-G01-Warm-Shader-Uniform-Work).

## Why it mattered

Any producer whose reflected bytes are compared or copied must initialize those bytes deterministically. Shared correctness prerequisites belong identically beneath both benchmark roles.

## Processing difference

~~~mermaid
flowchart LR
    A["Before: Unused stage-zero bump fields retained prior storage contents and created false dirtiness."] --> B["PR #138"]
    B --> C["After: Initialize reflected unused entries and prove deterministic consumed bytes with a canary sentinel."]
~~~

## Durable lesson

Any producer whose reflected bytes are compared or copied must initialize those bytes deterministically. Shared correctness prerequisites belong identically beneath both benchmark roles.

## Avoid repeating

- Do not infer correctness or cost from labels such as clean, finish, same handle, or disabled.
- Preserve the ownership, range, publication, retry, identity, or progress contract exposed by the PR.
- Keep focused correctness evidence separate from broad throughput claims.
- Re-run the relevant negative control when moving the mechanism to another renderer or subsystem.

## Evidence pointer

- [PR #138](https://github.com/Mainkill1/xemu/pull/138)
- Reviewed head: 0dc89c00cded21807f444e91034dd1afc8336fe5
- Primary technical reference: [Performance-Research-G01-Warm-Shader-Uniform-Work](Performance-Research-G01-Warm-Shader-Uniform-Work)

## Architecture

This page records what the PR taught us. Current design, source status, future experiments, and acceptance rules belong on the linked technical reference page.
