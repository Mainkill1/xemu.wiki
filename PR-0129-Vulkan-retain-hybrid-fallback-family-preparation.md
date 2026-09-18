# PR #129 — Vulkan: retain hybrid fallback family preparation

> **State:** Merged
> **Reviewed head:** 8e65ff8fc43a52d37ff59cf98e9f527a3930fdb6
> **Role:** Supporting implementation/test history. The primary technical reference is [Performance-Research-G07-Hybrid-Ubershader-Specialization](Performance-Research-G07-Hybrid-Ubershader-Specialization).

## Why it mattered

Shared family availability and per-owner admission are separate state. Retry ownership must survive deferral or failure, and fan-out only updates enrolled owners.

## Processing difference

~~~mermaid
flowchart LR
    A["Before: Ready fallback families could be missed and retry ownership could disappear."] --> B["PR #129"]
    B --> C["After: Probe canonical resources independently and retain owner lifecycle state."]
~~~

## Durable lesson

Shared family availability and per-owner admission are separate state. Retry ownership must survive deferral or failure, and fan-out only updates enrolled owners.

## Avoid repeating

- Do not infer correctness or cost from labels such as clean, finish, same handle, or disabled.
- Preserve the ownership, range, publication, retry, identity, or progress contract exposed by the PR.
- Keep focused correctness evidence separate from broad throughput claims.
- Re-run the relevant negative control when moving the mechanism to another renderer or subsystem.

## Evidence pointer

- [PR #129](https://github.com/Mainkill1/xemu/pull/129)
- Reviewed head: 8e65ff8fc43a52d37ff59cf98e9f527a3930fdb6
- Primary technical reference: [Performance-Research-G07-Hybrid-Ubershader-Specialization](Performance-Research-G07-Hybrid-Ubershader-Specialization)

## Architecture

This page records what the PR taught us. Current design, source status, future experiments, and acceptance rules belong on the linked technical reference page.
