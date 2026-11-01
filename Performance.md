# Performance
<!-- wiki-review: 2026-11-01; source=b71408480a3a979a9c584663e1d1f400904c8bb7; release-availability=see current summary -->

> Reviewed: **2026-11-01** · Source: [b7140848](https://github.com/Mainkill1/xemu/tree/b71408480a3a979a9c584663e1d1f400904c8bb7) · Availability: current main; stable/main boundaries are stated below.

Start with [measured outcomes](Measured-Results): the October comparison includes Windows PGR2 cadence gains, Deck PGR2 CPU/tail regressions and mixed Conker results. Its builds and conditions differ from November main. A faster component or a passing suite cannot establish a universal game speedup.

| Need | Reference |
| --- | --- |
| Delivered mechanism, default and availability | [Implemented](Performance-Implemented) · [Current status](Current-Status) |
| Exact tested outcomes and limitations | [Measured results](Measured-Results) |
| Latest stable versus main | [Release guide](Releases-and-Main) |
| Configure a named build | [Controls](Using-Performance-Controls) |
| Evaluate cadence, tails, CPU and correctness | [Methodology](Performance-Methodology) |
| Current PR/source inventory | [Change register](Current-Change-Register) |
| Measured experiments not in main | [Researched](Performance-Researched) |
| Remaining proposal scope | [Unproven](Performance-Unproven) |
| Mechanism classification | [Optimization catalog](Performance-Optimization-Catalog) · [Hot-path shortcuts](Hot-Path-Shortcuts) |

An implementation can be merged with bounded evidence; a measured experiment can close unmerged; a removed feature can have a preserved branch. Keep source presence, release availability, default, validation and measured benefit separate. Operational improvements include restored progress, correct bytes, fewer crashes and better diagnosis without manufactured FPS percentages.
