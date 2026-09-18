# PR #121 — PGRAPH: validate complete ZPASS report bounds

> **State:** Merged
> **Reviewed head:** e488a94f90a4bab15015716ce48e67c16be421c0
> **Role:** Supporting implementation/test history. The primary technical reference is [Memory-and-DMA](Memory-and-DMA).

## Why it mattered

Validate the complete memory transaction, not merely its starting address. Model inclusive DMA limits, exclusive backing sizes, and overflow with subtraction-safe arithmetic.

## Processing difference

~~~mermaid
flowchart LR
    A["Before: A report start could be in range while its 16-byte record extended beyond DMA or VRAM."] --> B["PR #121"]
    B --> C["After: Decode the full descriptor, validate the complete record, then serialize only on a proven span."]
~~~

## Durable lesson

Validate the complete memory transaction, not merely its starting address. Model inclusive DMA limits, exclusive backing sizes, and overflow with subtraction-safe arithmetic.

## Avoid repeating

- Do not infer correctness or cost from labels such as clean, finish, same handle, or disabled.
- Preserve the ownership, range, publication, retry, identity, or progress contract exposed by the PR.
- Keep focused correctness evidence separate from broad throughput claims.
- Re-run the relevant negative control when moving the mechanism to another renderer or subsystem.

## Evidence pointer

- [PR #121](https://github.com/Mainkill1/xemu/pull/121)
- Reviewed head: e488a94f90a4bab15015716ce48e67c16be421c0
- Primary technical reference: [Memory-and-DMA](Memory-and-DMA)

## Architecture

This page records what the PR taught us. Current design, source status, future experiments, and acceptance rules belong on the linked technical reference page.
