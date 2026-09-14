# Performance - Researched

Evidence exists, but the mechanism is **not** in current `main`. HOLD, failed, negative, reverted, and superseded experiments belong here when their evidence is worth preserving.

A failed experiment is researched—not unproven—because it tells us what not to repeat.

## Test methodology

| Research | Result | What we learned |
| --- | --- | --- |
| [PR #92 — snapshot lifecycle reproduction](https://github.com/Mainkill1/xemu/pull/92) | Negative result | Startup -loadvm did not reproduce the live snapshot-restore lifecycle; the failed method is preserved to avoid repeating it. |

## Vulkan

| Research | Result | What we learned |
| --- | --- | --- |
| [PR #83 — descriptor-pool experiment](https://github.com/Mainkill1/xemu/pull/83) | HOLD | Resource-capacity experiment retained as evidence; not promoted to a normal performance control. |
| [PR #85 — freshness correctness experiment](https://github.com/Mainkill1/xemu/pull/85) | HOLD | Freshness/invalidation work exposed correctness risk and remains research rather than a production shortcut. |
| [PR #87 — direct vertex writes](https://github.com/Mainkill1/xemu/pull/87) | HOLD | Trace work showed where GPU time lived, but did not justify treating render-pass time as removable overhead. |
| [PR #89 — bounded vertex versions](https://github.com/Mainkill1/xemu/pull/89) | HOLD | Versioning experiment remains useful engineering evidence but is not present in current main. |

## vCPU / TCG

| Research | Result | What we learned |
| --- | --- | --- |
| [PR #55 — interrupt/STI-shadow shortcut investigation](https://github.com/Mainkill1/xemu/pull/55) | HOLD | High-frequency path was measured, but removable CPU cost and interrupt correctness were not proven. |

## Full research history

See [[Pull Request Lessons|Pull-Request-Lessons]] for the per-PR evidence record, reviewed-head boundaries, before/after flows, and durable lessons.

When researched work later lands in `main`, its lifecycle home becomes [[Performance - Implemented|Performance-Implemented]]. The historical PR lesson remains as evidence.
