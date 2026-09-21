# Upstream PR #2965 — Flush when reusing Vulkan surface memory

[[← Upstream Work|Upstream-Work]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#2965](https://github.com/xemu-project/xemu/pull/2965) |
| State at 2026-09-21 audit | Open |
| Reviewed upstream head | `af087658e2960f0032436144b9c0d9087db33320` |
| Last upstream update seen | 2026-08-12 |
| Reviewed upstream base | `f9b14039e5bb56ae2d8f028e31e7cc19f13f7e12` |
| Fork baseline | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |
| Relationship | Adjacent coherence hazard, not duplicate |
| Related fork work | [Mainkill1/xemu#119](https://github.com/Mainkill1/xemu/pull/119), [Mainkill1/xemu#158](https://github.com/Mainkill1/xemu/pull/158) |
| Contribution priority | High |
| Upstream contact status | No comment posted by this audit. |

## Summary

Upstream protects queued GPU consumers when surface memory is reused. Fork #119/#158 protect newer guest writes from stale GPU readback. These are opposite ownership directions.

## Upstream scope

The hazard is an earlier queued GPU operation that still needs old resource contents when memory/resource state is reused or updated.

## Corresponding fork work

Fork #119 preserves guest writes over cached surfaces. Fork #158 propagates dirty state and maintains a persistent readback veto so stale GPU surfaces cannot overwrite newer guest texture memory.

## Difference that must remain explicit

A queue flush does not decide which copy of contents is authoritative. A guest-write veto does not guarantee safety for an earlier queued GPU consumer.

## Transferable regression and review cases

- Queued consumer of old surface contents survives resource reuse/update.
- Newer guest write survives a later stale-surface download.
- Run both hazards independently and in sequence.
- Track queue waits/finishes separately from dirty propagation and readback suppression.

## Suggested upstream handoff

Offer separate regression cases for both directions. Avoid the label “surface corruption fixed” without identifying the authoritative owner and pending consumers.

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
| 2026-09-21 | `af087658e296` | Fork/upstream source comparison recorded | Handoff prepared; nothing posted |

## References

- [Upstream PR #2965](https://github.com/xemu-project/xemu/pull/2965)
- [Fork repository](https://github.com/Mainkill1/xemu)
- [[Upstream Work|Upstream-Work]]
- [[Pull Request Lessons|Pull-Request-Lessons]]
