# Upstream PR #3006 — Convert unsupported inline vertex formats
<!-- wiki-review: 2026-11-01; source=b71408480a3a979a9c584663e1d1f400904c8bb7; release-availability=see current summary -->

[Upstream work](Upstream-Work) · [Actionable research](Upstream-Work-In-Need) · [Research and retired work](Research-and-Retired-Work)

## Current disposition — November 1, 2026

> **Reviewed:** November 1, 2026. Fork source: [`b7140848`](https://github.com/Mainkill1/xemu/tree/b71408480a3a979a9c584663e1d1f400904c8bb7) (full SHA `b71408480a3a979a9c584663e1d1f400904c8bb7`). Latest stable checked: [v0.8.136-0-g458730bf5373](https://github.com/Mainkill1/xemu/releases/tag/v0.8.136-0-g458730bf5373), September 30, source `458730bf5373f1f0d027450fef7443e3af7a3ae1`. GitHub state, branch recommendation, source presence and release availability are separate facts. See [current status](Current-Status) and [release versus main](Releases-and-Main).

| Current field | November 1, 2026 observation |
| --- | --- |
| GitHub source | [Upstream #3006](https://github.com/xemu-project/xemu/pull/3006) |
| GitHub state / draft | Open / Yes |
| Current head | `a0e2d3e7ee0e88e4ecf72abe3313936268274a50` |
| Originally reviewed head | `a0e2d3e7ee0e88e4ecf72abe3313936268274a50` |
| Last metadata update (UTC) | 2026-10-18T20:59:11Z |
| Head versus original review | Same recorded head; metadata/state updates do not indicate a new proposal-code head. |
| Current action | Open proposal; refresh integration and focused tests before handoff. |
| Fork/release availability | This upstream proposal’s GitHub state does not establish full fork/release inclusion. The historical overlap below is scoped to its recorded fork baseline; use the [current feature register](Current-Change-Register) for delivered fork behavior. |

The current head matches the recorded September review head. Later `updated_at` metadata does not establish changed proposal code. The original fork overlap remains a dated source comparison, not a fresh integration or native qualification result.

This refresh checked GitHub identity/state and the specific source boundaries named above. It did not rerun native games, XISO timings or integration qualification. Historical performance claims remain attached to their original heads.

## Historical review — September 21, 2026

The review below is preserved as written, including its original state, head, fork baseline and proposed handoff. Its present-tense statements apply to that dated review; the current disposition above governs today’s action.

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
