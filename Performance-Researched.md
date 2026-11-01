# Researched mechanisms
<!-- wiki-review: 2026-11-01; source=b71408480a3a979a9c584663e1d1f400904c8bb7; release-availability=see current summary -->

> Reviewed: **2026-11-01** · Source: [b7140848](https://github.com/Mainkill1/xemu/tree/b71408480a3a979a9c584663e1d1f400904c8bb7) · Availability: current main; stable/main boundaries are stated below.

These experiments have evidence worth preserving but are not delivered as the described end-to-end mechanism in reviewed main. GitHub state and recommendation differ: HOLD denotes incomplete/inconclusive qualification, while SKIPPED can record a stopped route. Neither alone means a feature has no possible value.

| Research | Disposition / lesson |
| --- | --- |
| [#83 descriptor pool](https://github.com/Mainkill1/xemu/pull/83), [#88 state reuse](https://github.com/Mainkill1/xemu/pull/88) |Closed unmerged; removing a named finish can displace waits rather than improve total progress. |
| [#87 direct vertex writes](https://github.com/Mainkill1/xemu/pull/87) |Closed unmerged; part of its direction is incorporated in delivered #89. [Current vertex route](Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime). |
| [#193 attenuation lookup](https://github.com/Mainkill1/xemu/pull/193) |Measured4096-entry candidate closed unmerged: cadence+0.70%, CPU−0.62%, p99+6.32% worse. [Detail](Hot-Path-Audio-Attenuation-Lookup). |
| [#195 stereo nibble table](https://github.com/Mainkill1/xemu/pull/195) |Closed unmerged; separate from delivered decoded-block cache #187. |
| [#184/#194/#196 prepared controls](https://github.com/Mainkill1/xemu/pull/194) |Closed unmerged; narrow callback-local CFG_FMT #191 is delivered, broader persistent cache is not. |
| [#330 cubemap copy](https://github.com/Mainkill1/xemu/pull/330), [#339 overlap](https://github.com/Mainkill1/xemu/pull/339), [#340 empty publication clocks](https://github.com/Mainkill1/xemu/pull/340) |Stopped/closed candidates; retained useful work counters did not establish acceptable whole-game outcomes. Preserve adverse tails and incomplete qualification. |
| [#318 occlusion](https://github.com/Mainkill1/xemu/pull/318) |Closed unmerged; directional+2.305% Deck cadence pair has mixed tails/worse max, not zero potential or a qualified broad gain. |
| [#319 GL recycling](https://github.com/Mainkill1/xemu/pull/319) |Open/HOLD; original campaign collected, B3/B4 stale traces need diagnosis before qualification. |
| [#55 interrupt/STI shadow](https://github.com/Mainkill1/xemu/pull/55), [#92 snapshot reproduction](https://github.com/Mainkill1/xemu/pull/92) |Measured research; high frequency is not removable cost; startup load did not reproduce live restore. |

#85 freshness and #89 bounded vertex versions are **merged/present**, so their current home is [Implemented](Performance-Implemented), while original PR lessons remain historical. [Current research and upstream actions](Research-and-Retired-Work) gives partial, removed and unmerged states. [PR lessons](Pull-Request-Lessons) retains original reasoning.
