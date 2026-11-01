# Performance optimization catalog
<!-- wiki-review: 2026-11-01; source=b71408480a3a979a9c584663e1d1f400904c8bb7; release-availability=see current summary -->

> Reviewed: **2026-11-01** · Source: [b7140848](https://github.com/Mainkill1/xemu/tree/b71408480a3a979a9c584663e1d1f400904c8bb7) · Availability: current main; stable/main boundaries are stated below.

Use separate fields for **source presence**, **release availability**, **default/apply behavior**, **validation** and **measured outcome**. Lifecycle is a browsing aid, not proof of a speedup or a shipment date.

| Section | Meaning |
| --- | --- |
| [Implemented](Performance-Implemented) |Mechanism exists in reviewed main; availability, default and limits are explicit. |
| [Researched](Performance-Researched) |Evidence exists for a mechanism not delivered as described; rejected and superseded work remains useful. |
| [Unproven](Performance-Unproven) |Remaining proposal scope lacks accepted runtime benefit; partial delivered components are separately identified. |
| [Current register](Current-Change-Register) |All 43 later merges including tests/docs/removals, with individual source/PR records. |
| [Research and retired work](Research-and-Retired-Work) |GitHub state, maintainer disposition and actual availability. |

Caches, structural changes, resource policies and approximations are distinct mechanism types. A user toggle does not turn them all into shortcuts. [Hot-path shortcuts](Hot-Path-Shortcuts) covers guarded bypasses; [controls](Using-Performance-Controls) is the operating guide. [Methodology](Performance-Methodology), [measured evidence](Measured-Results) and [debugging tools](Debugging-Tools-and-Commands) support evaluation.
