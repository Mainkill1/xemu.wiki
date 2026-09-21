# Upstream PR #3000 — Compile SPIR-V for the supported device version

[[← Upstream Work|Upstream-Work]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#3000](https://github.com/xemu-project/xemu/pull/3000) |
| State at 2026-09-21 audit | Open |
| Reviewed upstream head | `c53e813ec7a22fa1ae38ea5617bef601f26c0fbf` |
| Last upstream update seen | 2026-09-06 |
| Reviewed upstream base | `f9b14039e5bb56ae2d8f028e31e7cc19f13f7e12` |
| Fork baseline | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |
| Relationship | Related target-selection and persistent-identity work |
| Related fork work | [Mainkill1/xemu#70](https://github.com/Mainkill1/xemu/pull/70), [Mainkill1/xemu#75](https://github.com/Mainkill1/xemu/pull/75) |
| Contribution priority | High |
| Upstream contact status | No comment posted by this audit. |

## Summary

Upstream selects a SPIR-V target compatible with the device. The fork’s relevant lesson is that persistent artifact identity must include that effective target.

## Upstream scope

The compiler target should follow the Vulkan/SPIR-V version actually supported and enabled for the selected physical device.

## Corresponding fork work

Fork #75 makes physical-device selection and reporting explicit enough to verify the effective adapter. Fork #70 includes target environment and compiler policy in persistent SPIR-V identity.

## Difference that must remain explicit

Adapter selection does not itself prove the compiler target is correct. Source text alone is not a sufficient cache key across target or compiler-policy changes.

## Transferable regression and review cases

- Two supported device target levels produce distinct cache identities for identical GLSL.
- A cache written for one target is not adopted under another.
- Selected physical device, enabled Vulkan version/features, compiler target, and pipeline consumption agree.
- Unsupported targets fail before publication without poisoning a compatible cache entry.

## Suggested upstream handoff

Ask that #2993, #2999, and #3000 be reviewed together at the identity boundary. Offer #70’s exact-source/target cache tests.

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
| 2026-09-21 | `c53e813ec7a2` | Fork/upstream source comparison recorded | Handoff prepared; nothing posted |

## References

- [Upstream PR #3000](https://github.com/xemu-project/xemu/pull/3000)
- [Fork repository](https://github.com/Mainkill1/xemu)
- [[Upstream Work|Upstream-Work]]
- [[Pull Request Lessons|Pull-Request-Lessons]]
