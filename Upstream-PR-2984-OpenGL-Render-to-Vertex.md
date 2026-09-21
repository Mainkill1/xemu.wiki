# Upstream PR #2984 — OpenGL render-to-vertex-buffer support

[[← Upstream Work|Upstream-Work]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#2984](https://github.com/xemu-project/xemu/pull/2984) |
| State at 2026-09-21 audit | Open |
| Reviewed upstream head | `cc576956ee5bd5645cc48891f8210632c5aab06a` |
| Last upstream update seen | 2026-09-18 |
| Reviewed upstream base | `f9b14039e5bb56ae2d8f028e31e7cc19f13f7e12` |
| Fork baseline | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |
| Relationship | Partial overlap |
| Related fork work | [Mainkill1/xemu#125](https://github.com/Mainkill1/xemu/pull/125) |
| Contribution priority | Highest |
| Upstream contact status | No comment posted by this audit. |

## Summary

Upstream adds OpenGL render-to-vertex-buffer support, including native-resolution treatment for surfaces later consumed as vertex data. Fork #125 covers the surface-reconciliation and exact-fetch portion, not the full scaling design.

## Upstream scope

The proposal downloads GPU-authored surfaces before vertex use and remembers surfaces used as vertex data so future rendering can use a compatible native-resolution representation.

## Corresponding fork work

Fork #125 computes the actual fetched range, downloads overlapping GPU-owned surfaces, and invalidates the quick upload skip when the download changed guest bytes.

## Difference that must remain explicit

The per-surface scale policy is separate and needs its own qualification at increased render scales. The reviewed 16-address history stops incrementing at 16 while replacement uses `count % 16`, which repeatedly selects slot zero after full capacity unless another cursor exists.

## Transferable regression and review cases

- A downloaded GPU surface overlaps a vertex range already covered by the GL mirror; quick-upload skip must not suppress copying the new bytes.
- Element size different from stride, zero stride, first/last vertex offsets, and exact boundary overlap.
- Native and increased render scales produce equivalent vertex input.
- More than 16 distinct surface addresses exercise an explicit ring or deliberate retention policy.

## Suggested upstream handoff

Offer #125’s fetch-range helper, quick-skip invalidation, and `XemuGpuSurfaceVertexAttributeReadback`. State clearly that native-resolution surface selection remains upstream-specific.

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
| 2026-09-21 | `cc576956ee5b` | Fork/upstream source comparison recorded | Handoff prepared; nothing posted |

## References

- [Upstream PR #2984](https://github.com/xemu-project/xemu/pull/2984)
- [Fork repository](https://github.com/Mainkill1/xemu)
- [[Upstream Work|Upstream-Work]]
- [[Pull Request Lessons|Pull-Request-Lessons]]
