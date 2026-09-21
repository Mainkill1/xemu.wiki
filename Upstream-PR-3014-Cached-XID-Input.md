# Upstream PR #3014 — Cached host input outside the BQL

[[← Upstream Work|Upstream-Work]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#3014](https://github.com/xemu-project/xemu/pull/3014) |
| State at 2026-09-21 audit | Open draft |
| Reviewed upstream head | `4b7b26fb43d63ab0059feab94a607d825fe3268e` |
| Last upstream update seen | 2026-09-07 |
| Reviewed upstream base | `f9b14039e5bb56ae2d8f028e31e7cc19f13f7e12` |
| Fork baseline | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |
| Relationship | Complementary to virtual-controller presence repair |
| Related fork work | [Mainkill1/xemu#160](https://github.com/Mainkill1/xemu/pull/160) |
| Contribution priority | Medium |
| Upstream contact status | No comment posted by this audit. |

## Summary

Upstream caches host input for use outside the BQL. Fork #160 separates guest-visible virtual controller presence from physical provider availability.

## Upstream scope

The proposal changes input ownership/timing so emulated-device reads do not require the same host-provider access under the big QEMU lock.

## Corresponding fork work

Fork #160 ensures a configured Xbox controller remains connected to the guest when no host provider is attached and produces neutral input until a provider becomes available.

## Difference that must remain explicit

Neutral cached input, provider lifetime, virtual-device lifetime, and lock avoidance are separate contracts. A provider detach must not invalidate storage still read by the guest device.

## Transferable regression and review cases

- No host provider yields a connected guest controller with neutral reports.
- Provider attach, detach, and reassignment preserve cached-report ownership.
- Poll/update races do not expose freed provider data.
- Snapshot/load restores virtual presence and valid neutral/cached state.

## Suggested upstream handoff

Offer #160’s missing-provider and reassignment cases. Do not equate virtual presence with safe lock-free cache ownership.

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
| 2026-09-21 | `4b7b26fb43d6` | Fork/upstream source comparison recorded | Handoff prepared; nothing posted |

## References

- [Upstream PR #3014](https://github.com/xemu-project/xemu/pull/3014)
- [Fork repository](https://github.com/Mainkill1/xemu)
- [[Upstream Work|Upstream-Work]]
- [[Pull Request Lessons|Pull-Request-Lessons]]
