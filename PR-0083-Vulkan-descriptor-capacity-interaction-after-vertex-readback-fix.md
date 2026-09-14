# PR #83 — Vulkan: descriptor-capacity interaction after vertex readback fix

[PR #83](https://github.com/Mainkill1/xemu/pull/83)

## Status

- **GitHub state:** Open draft
- **Disposition at review:** Negative / HOLD
- **Current head at review:** `5717357917abdd92e7c344d9e4f1b36b6fa61afa` (`feature/vulkan-descriptor-capacity-morrowind`)
- **Reviewed head:** `5717357917abdd92e7c344d9e4f1b36b6fa61afa`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `fix/vulkan-vertex-surface-freshness` at `2163208fdc49c7f6b4834bce98e6a11b494d4241`
- **Subsystem:** Vulkan memory / synchronization

**Review freshness:** current at the reviewed head. Before acting on this open/draft PR, compare the live GitHub head with **Reviewed head** below. If it differs, treat implementation details, file impact, flow, and result qualification as stale until re-reviewed. The historical lesson remains valid unless newer evidence explicitly overturns it.

## At a glance

- **What it changes:** Vulkan: descriptor-capacity interaction after vertex readback fix
- **Why it was attempted:** Morrowind used about 1,151 descriptor-update calls per guest frame with a 1,024 graphics descriptor-set pool. This PR raises that pool to 2,048 sets; no command ordering or query behavior changes. Alone on current main, the change removed NEED BUFFER SPACE but moved the wait to a later SURFACE DOWN readback. PR 85 removes the false vertex-triggered readback, so the combined tree tests whether both early waits can disappear.
- **Current/final result:** Negative/HOLD: increasing descriptor capacity removed one local finish pressure but did not establish a net throughput improvement.
- **Lesson:** Removing a descriptor-capacity finish does not prove faster execution when the same completion dependency moves to a later submit/fence boundary.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +1/-1 | Renderer-owned state needed by the implementation. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest vertex bytes change] --> B[Resolve source/freshness] --> C[Upload/storage ordering] --> D[Draw]
    end
    subgraph PR_83[PR #83]
        E[Guest vertex bytes change] --> F[PR #83 lifetime/bounds rule] --> G[Qualified fast path or safe fallback] --> H[Draw]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “Vulkan: descriptor-capacity interaction after vertex readback fix”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Negative/HOLD: increasing descriptor capacity removed one local finish pressure but did not establish a net throughput improvement.

## Lesson learned

Removing a descriptor-capacity finish does not prove faster execution when the same completion dependency moves to a later submit/fence boundary.

## Avoid repeating

Do not use fewer local finishes as the acceptance metric. Track total submissions, waits, and guest progress to prove work was removed rather than relocated.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/pull/33
- https://github.com/Mainkill1/xemu-perf-tests/pull/32

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #85](https://github.com/Mainkill1/xemu/pull/85)
