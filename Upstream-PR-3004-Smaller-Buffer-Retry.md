# Upstream PR #3004 — Retry a smaller Vulkan buffer after allocation failure

[[← Upstream Work|Upstream-Work]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#3004](https://github.com/xemu-project/xemu/pull/3004) |
| State at 2026-09-21 audit | Open |
| Reviewed upstream head | `d9dc31924b5524d8f67d88c83fb714ecf16e677e` |
| Last upstream update seen | 2026-09-06 |
| Reviewed upstream base | `f9b14039e5bb56ae2d8f028e31e7cc19f13f7e12` |
| Fork baseline | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |
| Relationship | Complementary allocation fallback |
| Related fork work | Related transient-buffer growth/failure-handling work |
| Contribution priority | Medium |
| Upstream contact status | No comment posted by this audit. |

## Summary

The PR retries a smaller allocation when the preferred Vulkan buffer cannot be allocated.

## Upstream scope

A successful fallback size must become the authoritative capacity everywhere, rather than retaining requested-size assumptions.

## Corresponding fork work

Downstream preparation paths emphasize explicit allocation failure and bounded fallback rather than assertion or silent partial setup.

## Difference that must remain explicit

Retrying allocation alone is insufficient if descriptors, staging buffers, copy bounds, or reservation counters retain the larger size.

## Transferable regression and review cases

- Force first allocation failure and second success at a smaller size.
- Propagate actual capacity to staging/device pairing, descriptors, copies, and allocators.
- All retries fail: initialization returns a controlled error without partial live objects.
- Renderer recreation does not reuse stale capacity.

## Suggested upstream handoff

Offer allocation-failure cleanup patterns and require actual-size propagation checks.

## Claims this page does not support

- It does not prove the upstream branch merges cleanly with current upstream.
- It does not prove a native correctness or performance result unless a linked exact-head run says so.
- It does not transfer favorable performance percentages between hardware, renderers, games, or source heads.
- It does not authorize posting a comment or review upstream.

## Before sending anything upstream

- [ ] Refresh the PR state, head SHA, description, changed files, and newest review comments.
- [ ] Recheck the corresponding fork implementation on current `main`.
- [ ] Run or cite the narrow regression on an exact source state.
- [ ] Verify every public link and remove private paths, captures, game data, credentials, and internal logs.
- [ ] Phrase source concerns as source concerns and reproductions as reproductions.
- [ ] State the uncovered behavior and evidence limit.
- [ ] Add the posted URL and upstream response to this page.

## Tracking log

| Date | Upstream head | Action | Result |
| --- | --- | --- | --- |
| 2026-09-21 | `d9dc31924b55` | Fork/upstream source comparison recorded | Handoff prepared; nothing posted |

## References

- [Upstream PR #3004](https://github.com/xemu-project/xemu/pull/3004)
- [Fork repository](https://github.com/Mainkill1/xemu)
- [[Upstream Work|Upstream-Work]]
- [[Pull Request Lessons|Pull-Request-Lessons]]
