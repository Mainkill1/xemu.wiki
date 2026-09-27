# xemu Technical Wiki

Architecture-focused documentation for how xemu works internally.

| Area | Start here |
| --- | --- |
| System | [[System-Architecture]] |
| CPU | [[CPU-and-vCPU-Execution]] |
| Timing | [[Timing-Clocks-and-Timers]] |
| Graphics | [[NV2A-Graphics-Architecture]] |
| Hardware oddities | [[Hardware-Oddities]] |
| Performance | [[Performance]] |
| Development | [[Development]] |
| Development status (September 26, 2026) | [[Development-Status-2026-09-26]] |
| Upstream rework shortlist | [[Upstream-Work-In-Need]] |

The detailed subsystem tree is in the sidebar. Architecture pages describe the current implementation; experimental branches and pull requests are kept in **Development** or in a page's **Related Development** section so research status does not replace permanent documentation.

For the dated inventory of merged work, open drafts, and tracked issues, see [[Development status — September 26, 2026|Development-Status-2026-09-26]].

For places where xemu intentionally abstracts, shortcuts, or only partially models the physical console, start with [[Hardware Fidelity & Emulation Boundaries|Hardware-Fidelity-and-Emulation-Boundaries]]. For sourced Xbox hardware observations, NVIDIA-family leads, and tests that distinguish them, start with [[Hardware Oddities|Hardware-Oddities]].

<!-- advanced-shortcut-planned-testing:start -->
## Advanced shortcut planning

- [[Advanced Shortcut Planned Testing|Advanced-Shortcut-Planned-Testing]] — implementation ownership, safe reference routes, and the planned same-binary qualification matrix for Advanced performance controls.
<!-- advanced-shortcut-planned-testing:end -->
