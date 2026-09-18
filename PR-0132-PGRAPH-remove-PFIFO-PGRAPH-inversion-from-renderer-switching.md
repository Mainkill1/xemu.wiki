# PR #132 — PGRAPH: remove PFIFO/PGRAPH inversion from renderer switching

> **State:** Merged
> **Reviewed head:** c4fd545dbadf375e46cc78e063b51a318e50acbe
> **Role:** Supporting implementation/test history. The primary technical reference is [Performance-Research-C04-PFIFO-PGRAPH-Dispatch-Handoffs](Performance-Research-C04-PFIFO-PGRAPH-Dispatch-Handoffs).

## Why it mattered

Lock ordering is insufficient when progress depends on another thread acquiring those locks. Use phased handoff, nonblocking acquisition, bounded progress service, and event-driven retry.

## Processing difference

~~~mermaid
flowchart LR
    A["Before: Renderer switch could hold or reacquire locks while framebuffer sync needed render progress."] --> B["PR #132"]
    B --> C["After: Explicit handoff phases drop incompatible locks and service progress before finalize/init."]
~~~

## Durable lesson

Lock ordering is insufficient when progress depends on another thread acquiring those locks. Use phased handoff, nonblocking acquisition, bounded progress service, and event-driven retry.

## Avoid repeating

- Do not infer correctness or cost from labels such as clean, finish, same handle, or disabled.
- Preserve the ownership, range, publication, retry, identity, or progress contract exposed by the PR.
- Keep focused correctness evidence separate from broad throughput claims.
- Re-run the relevant negative control when moving the mechanism to another renderer or subsystem.

## Evidence pointer

- [PR #132](https://github.com/Mainkill1/xemu/pull/132)
- Reviewed head: c4fd545dbadf375e46cc78e063b51a318e50acbe
- Primary technical reference: [Performance-Research-C04-PFIFO-PGRAPH-Dispatch-Handoffs](Performance-Research-C04-PFIFO-PGRAPH-Dispatch-Handoffs)

## Architecture

This page records what the PR taught us. Current design, source status, future experiments, and acceptance rules belong on the linked technical reference page.
