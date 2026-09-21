# Upstream PR #819 — Move snapshot surface download into savevm hook

[[← Upstream Work|Upstream-Work]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#819](https://github.com/xemu-project/xemu/pull/819) |
| State at 2026-09-21 audit | Open |
| Reviewed upstream head | `3e633bbbc04969f07d782b43eea62fcdd1e4028b` |
| Last upstream update seen | 2026-01-21 |
| Reviewed upstream base | `f9b14039e5bb56ae2d8f028e31e7cc19f13f7e12` |
| Fork baseline | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |
| Relationship | Older lifecycle overlap requiring hook-level comparison |
| Related fork work | [Mainkill1/xemu#50](https://github.com/Mainkill1/xemu/pull/50), [Mainkill1/xemu#53](https://github.com/Mainkill1/xemu/pull/53), [Mainkill1/xemu#119](https://github.com/Mainkill1/xemu/pull/119), [Mainkill1/xemu#158](https://github.com/Mainkill1/xemu/pull/158) |
| Contribution priority | High |
| Upstream contact status | No comment posted by this audit. |

## Summary

This older PR addresses snapshot surface reconciliation when saving/loading an already-paused VM does not receive the state transition normally used to trigger downloads.

## Upstream scope

The proposal moves surface download into the savevm hook so paused snapshots capture authoritative graphics memory.

## Corresponding fork work

Fork #50 balances paused snapshot saves and failure cleanup. #53 quiesces DSP state before load. #119/#158 refine guest/GPU surface authority and stale-readback prevention.

## Difference that must remain explicit

These changes cover adjacent lifecycle and coherence rules but are not automatically equivalent to executing surface download at the correct savevm hook. They must be compared at actual pause/save/load callbacks.

## Transferable regression and review cases

- Save while running and while already paused.
- Repeat save/load with no resume transition between operations.
- Verify authoritative surface contents and dirty ownership after restore.
- Failure during save/download releases pause and resource ownership correctly.
- Audio/DSP and renderer quiescence ordering remains valid.

## Suggested upstream handoff

Offer #50’s paused-snapshot cleanup and current surface-authority tests. Do not declare #819 redundant without hook-level tracing.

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
| 2026-09-21 | `3e633bbbc049` | Fork/upstream source comparison recorded | Handoff prepared; nothing posted |

## References

- [Upstream PR #819](https://github.com/xemu-project/xemu/pull/819)
- [Fork repository](https://github.com/Mainkill1/xemu)
- [[Upstream Work|Upstream-Work]]
- [[Pull Request Lessons|Pull-Request-Lessons]]
