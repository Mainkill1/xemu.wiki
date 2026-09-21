# Upstream PR #2995 — Keep occlusion queries inside render passes

[[← Upstream Work In Need|Upstream-Work-In-Need]]

| Field | Value |
| --- | --- |
| Upstream PR | [xemu-project/xemu#2995](https://github.com/xemu-project/xemu/pull/2995) |
| Audit state | Candidate for fork rework; refresh before implementation |
| Fork baseline reviewed | `82d04d84bdb3de956f20c3537e1da2cece0e8da2` |
| Priority | First Vulkan performance experiment |
| Upstream contact | No comment posted by this audit |

## Candidate

Reset query pools before render-pass work where possible, leaving query begin
and end inside the pass. Preserve the renderer's report lifecycle, including
segment accumulation and every path that ends a pass.

## Required proof

- Force a tiny pool: capacity pressure retires work or follows another bounded
  policy without aborting.
- A report split by a pass transition has the same guest-visible result.
- Exercise clears, target changes, transient-buffer rollover, and growth.
- Measure pass breaks, resets, segments, submissions, GPU duration, and
  guest-progress tails on one deterministic query-heavy scene.

The upstream Raspberry Pi measurement is motivation only; it predicts neither
performance nor correctness on other devices.

## References

- [Upstream PR #2995](https://github.com/xemu-project/xemu/pull/2995)
- [[Upstream Work In Need|Upstream-Work-In-Need]]
- [[Vulkan Performance|Vulkan-Performance]]
