# Upstream PR #2977 — Select valid compute workgroups

[[← Upstream Work In Need|Upstream-Work-In-Need]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#2977](https://github.com/xemu-project/xemu/pull/2977) |
| Audit state | Small compatibility repair candidate; refresh before implementation |
| Fork baseline reviewed | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |

## Candidate

Correct the workgroup-reduction loop so an initial dimension exceeding the
device limit cannot bypass the only decrement. Preserve divisibility and total
invocation constraints.

## Required proof

- Table-driven cases for dimension limits, total invocation limits, and
  divisibility.
- Renderer initialization rejects or selects a valid configuration on controlled
  device limits.
- No broad benchmark is needed; this is a device-compatibility boundary.

## References

- [Upstream PR #2977](https://github.com/xemu-project/xemu/pull/2977)
- [[Upstream Work In Need|Upstream-Work-In-Need]]
- [[Vulkan Renderer|Vulkan-Renderer]]
