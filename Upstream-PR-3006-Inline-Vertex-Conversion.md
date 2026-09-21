# Upstream PR #3006 — Convert unsupported inline vertex formats

[[← Upstream Work|Upstream-Work]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#3006](https://github.com/xemu-project/xemu/pull/3006) |
| State at 2026-09-21 audit | Open draft |
| Reviewed upstream head | `a0e2d3e7ee0e88e4ecf72abe3313936268274a50` |
| Last upstream update seen | 2026-09-06 |
| Reviewed upstream base | `f9b14039e5bb56ae2d8f028e31e7cc19f13f7e12` |
| Fork baseline | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |
| Relationship | Third step in upstream vertex-conversion series |
| Related fork work | [Mainkill1/xemu#10](https://github.com/Mainkill1/xemu/pull/10), [Mainkill1/xemu#123](https://github.com/Mainkill1/xemu/pull/123) |
| Contribution priority | Medium |
| Upstream contact status | No comment posted by this audit. |

## Summary

This extends unsupported-format conversion to inline vertex input and depends conceptually on the earlier remap/conversion work.

## Upstream scope

Inline arrays have packet-level admission and layout semantics in addition to format conversion.

## Corresponding fork work

Fork #10/#123 provide atomic packet admission across bulk/scalar/traced paths. Vertex-range work supplies lifetime lessons for staged destinations.

## Difference that must remain explicit

Packet validation does not validate converted numeric semantics. The inline path must preserve method ordering, vertex assembly, and provoking-vertex rules.

## Transferable regression and review cases

- Oversized inline packets reject before conversion or draw-state mutation.
- Bulk and scalar/traced inputs produce identical converted vertices.
- Native-supported and converted formats preserve vertex count and primitive assembly.
- Sequence qualification follows #2997 → #3002 → #3006.

## Suggested upstream handoff

Offer packet atomicity tests and insist conversion remains after successful complete-packet admission.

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
| 2026-09-21 | `a0e2d3e7ee0e` | Fork/upstream source comparison recorded | Handoff prepared; nothing posted |

## References

- [Upstream PR #3006](https://github.com/xemu-project/xemu/pull/3006)
- [Fork repository](https://github.com/Mainkill1/xemu)
- [[Upstream Work|Upstream-Work]]
- [[Pull Request Lessons|Pull-Request-Lessons]]
