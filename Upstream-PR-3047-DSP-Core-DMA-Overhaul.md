# Upstream PR #3047 — DSP core and DMA performance/accuracy overhaul

[[← Upstream Work|Upstream-Work]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#3047](https://github.com/xemu-project/xemu/pull/3047) |
| State at 2026-09-21 audit | Open draft |
| Reviewed upstream head | `5b1c1404c55a8748143ab37e4141b6779f656703` |
| Last upstream update seen | 2026-09-14 |
| Reviewed upstream base | `f9b14039e5bb56ae2d8f028e31e7cc19f13f7e12` |
| Fork baseline | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |
| Relationship | Complementary snapshot lifecycle requirement |
| Related fork work | [Mainkill1/xemu#53](https://github.com/Mainkill1/xemu/pull/53) |
| Contribution priority | Medium |
| Upstream contact status | No comment posted by this audit. |

## Summary

The upstream DSP execution/DMA overhaul must preserve pause, quiesce, snapshot, restore, and resume ownership.

## Upstream scope

The PR changes DSP core and DMA behavior for performance and accuracy.

## Corresponding fork work

Fork #53 quiesces DSP execution before snapshot load and resumes through a controlled lifecycle. Its reproducer is more relevant than renderer FPS data.

## Difference that must remain explicit

A faster/new DSP core does not automatically preserve snapshot worker and DMA ownership. Successful ordinary playback does not qualify paused/load transitions.

## Transferable regression and review cases

- Snapshot while DSP work/DMA is active, then restore repeatedly.
- Pause → save → load while already paused.
- Quiesce acknowledgment precedes state replacement; resume occurs exactly once.
- Backend switch/shutdown leaves no worker touching replaced state.
- Compare audio and guest-visible DSP state after restore.

## Suggested upstream handoff

Offer #53’s snapshot-load quiescence contract and reproducer as lifecycle qualification for the new core.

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
| 2026-09-21 | `5b1c1404c55a` | Fork/upstream source comparison recorded | Handoff prepared; nothing posted |

## References

- [Upstream PR #3047](https://github.com/xemu-project/xemu/pull/3047)
- [Fork repository](https://github.com/Mainkill1/xemu)
- [[Upstream Work|Upstream-Work]]
- [[Pull Request Lessons|Pull-Request-Lessons]]
