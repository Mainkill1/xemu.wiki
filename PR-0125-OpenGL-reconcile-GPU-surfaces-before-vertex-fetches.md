# PR #125 — OpenGL: reconcile GPU surfaces before vertex fetches

> **State:** Merged
> **Reviewed head:** 65e535318209548ccb6d0ddd9148794e2f3586f8
> **Role:** Supporting implementation/test history. The primary technical reference is [OpenGL-Renderer](OpenGL-Renderer).

## Why it mattered

Resolve the complete consumed span and newest representation before CPU pointers or decoding. Scope lifecycle must stay submitted once any segment submits.

## Processing difference

~~~mermaid
flowchart LR
    A["Before: Vertex fetch could consume stale mirrored bytes and later rejected/empty segments could obscure earlier submission."] --> B["PR #125"]
    B --> C["After: Checked span then surface reconciliation then mirror/decode; SUBMITTED dominates the scope."]
~~~

## Durable lesson

Resolve the complete consumed span and newest representation before CPU pointers or decoding. Scope lifecycle must stay submitted once any segment submits.

## Avoid repeating

- Do not infer correctness or cost from labels such as clean, finish, same handle, or disabled.
- Preserve the ownership, range, publication, retry, identity, or progress contract exposed by the PR.
- Keep focused correctness evidence separate from broad throughput claims.
- Re-run the relevant negative control when moving the mechanism to another renderer or subsystem.

## Evidence pointer

- [PR #125](https://github.com/Mainkill1/xemu/pull/125)
- Reviewed head: 65e535318209548ccb6d0ddd9148794e2f3586f8
- Primary technical reference: [OpenGL-Renderer](OpenGL-Renderer)

## Architecture

This page records what the PR taught us. Current design, source status, future experiments, and acceptance rules belong on the linked technical reference page.
