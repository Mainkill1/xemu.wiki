# Upstream PR #3028 — Avoid whole-page TB invalidation for same-page stores

[[← Upstream Work In Need|Upstream-Work-In-Need]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#3028](https://github.com/xemu-project/xemu/pull/3028) |
| Audit state | Focused CPU experiment; refresh before implementation |
| Fork baseline reviewed | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |

## Candidate

Use precise translation-block overlap checking for a store on the page occupied
by the executing block, instead of invalidating every same-page write.

## Required proof

- Unrelated same-page data stores avoid needless invalidation.
- Writes that modify executing instructions still invalidate correctly.
- Two-page blocks and writes without a current CPU preserve existing behavior.
- Count invalidations, retranslations, and guest progress on exact heads.

This is not a request to broaden TCG invalidation semantics. Its value depends
on measured same-page stores that do not overlap translated instructions.

## References

- [Upstream PR #3028](https://github.com/xemu-project/xemu/pull/3028)
- [[Upstream Work In Need|Upstream-Work-In-Need]]
- [[CPU and vCPU Execution|CPU-and-vCPU-Execution]]
