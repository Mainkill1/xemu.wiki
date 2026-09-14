# Performance Optimization Catalog

Choose the lifecycle first:

| Section | Meaning |
| --- | --- |
| [[Performance - Implemented|Performance-Implemented]] | Mechanism exists in current `main`. |
| [[Performance - Researched|Performance-Researched]] | Real xemu evidence exists, but the mechanism is not in current `main`. |
| [[Performance - Unproven|Performance-Unproven]] | Source-backed candidate; runtime value is not yet established. |

Mechanism type is separate from lifecycle. A page may describe a shortcut, cache, structural optimization, resource policy, or approximation; its lifecycle tells you how much xemu evidence exists.

## Guides

- [[Performance Methodology|Performance-Methodology]] — how performance claims are qualified.
- [[Using Performance Controls|Using-Performance-Controls]] — requested/effective state, restart and cache hygiene.
- [[Hot-Path Shortcuts|Hot-Path-Shortcuts]] — what qualifies as a true bypass/shortcut.
- [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]] — reference-route and bypass testing.
- [[Debugging Lag & Hot-Path Analysis|Debugging-Lag-and-Hot-Path-Analysis]] — finding the real bottleneck.
- [[Debugging Tools & Commands|Debugging-Tools-and-Commands]] — ETW/WPA/xperf/DWARF and attribution commands.
- [[Pull Request Lessons|Pull-Request-Lessons]] — preserved evidence from completed, failed and held work.
