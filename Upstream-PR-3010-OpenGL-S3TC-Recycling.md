# Upstream PR #3010 — Native S3TC uploads and GL texture recycling

[[← Upstream Work|Upstream-Work]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#3010](https://github.com/xemu-project/xemu/pull/3010) |
| State at 2026-09-21 audit | Open draft |
| Reviewed upstream head | `2e39fed36955cd7b994a702ad9bc0896bfc931bc` |
| Last upstream update seen | 2026-09-06 |
| Reviewed upstream base | `f9b14039e5bb56ae2d8f028e31e7cc19f13f7e12` |
| Fork baseline | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |
| Relationship | Complementary compressed-layout tests |
| Related fork work | [Mainkill1/xemu#127](https://github.com/Mainkill1/xemu/pull/127) |
| Contribution priority | Medium |
| Upstream contact status | No comment posted by this audit. |

## Summary

Upstream combines native compressed uploads with OpenGL texture-object recycling. Fork #127 contributes checked compressed cubemap/mip layout cases, not object recycling.

## Upstream scope

The proposal reduces texture-streaming cost through native S3TC upload and reuse of GL texture objects.

## Corresponding fork work

Fork #127 fixes checked cubemap face stride. Related downstream work covers compressed mip sizing and copy alignment for tiny levels.

## Difference that must remain explicit

A correct top-level texture does not qualify the mip chain, cubemap faces, or recycled-object state. Object recycling and compressed-source layout are distinct concerns.

## Transferable regression and review cases

- Tiny BC mip levels retain minimum block storage.
- Every cubemap face uses checked face/mip offsets.
- Entire mip chain consistently uses compressed or expanded representation.
- Recycled objects reset dimensions, format, sampler-relevant state, and completeness.
- Native and fallback upload paths produce equivalent images.

## Suggested upstream handoff

Offer #127’s cubemap/tiny-mip tests. Do not claim downstream has implemented the recycling mechanism.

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
| 2026-09-21 | `2e39fed36955` | Fork/upstream source comparison recorded | Handoff prepared; nothing posted |

## References

- [Upstream PR #3010](https://github.com/xemu-project/xemu/pull/3010)
- [Fork repository](https://github.com/Mainkill1/xemu)
- [[Upstream Work|Upstream-Work]]
- [[Pull Request Lessons|Pull-Request-Lessons]]
