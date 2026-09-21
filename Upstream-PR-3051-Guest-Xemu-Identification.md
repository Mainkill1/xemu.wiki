# Upstream PR #3051 — Guest-visible xemu identification and version

[[← Upstream Work|Upstream-Work]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#3051](https://github.com/xemu-project/xemu/pull/3051) |
| State at 2026-09-21 audit | Open |
| Reviewed upstream head | `3b4c7f97f0f33b8fc68724b69d7a58d91db86ecb` |
| Last upstream update seen | 2026-09-17 |
| Reviewed upstream base | `f9b14039e5bb56ae2d8f028e31e7cc19f13f7e12` |
| Fork baseline | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |
| Relationship | Useful for test identity; not a replacement for artifact hashes |
| Related fork work | Release/version identity workflow |
| Contribution priority | Medium |
| Upstream contact status | No comment posted by this audit. |

## Summary

Guest-visible emulator identification can improve automated test reports, while host-side hashes remain the authoritative binary identity.

## Upstream scope

The PR adds an I/O mechanism allowing guest software to interrogate xemu.

## Corresponding fork work

The fork’s release process records branch/build identity and executable hashes for test artifacts.

## Difference that must remain explicit

A guest-visible version string can be stale, customized, or shared across byte-different builds. It cannot replace commit/tree, executable hash, toolchain, and configuration identity.

## Transferable regression and review cases

- Guest obtains stable identification through the documented I/O contract.
- Release/version strings are generated from the intended source state.
- Unknown/older guests see safe behavior.
- Host runner records both guest-reported identity and executable SHA-256 and rejects contradictions.

## Suggested upstream handoff

Offer the fork’s manifest fields and version-labeling lessons. Keep cryptographic host artifact identity mandatory.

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
| 2026-09-21 | `3b4c7f97f0f3` | Fork/upstream source comparison recorded | Handoff prepared; nothing posted |

## References

- [Upstream PR #3051](https://github.com/xemu-project/xemu/pull/3051)
- [Fork repository](https://github.com/Mainkill1/xemu)
- [[Upstream Work|Upstream-Work]]
- [[Pull Request Lessons|Pull-Request-Lessons]]
