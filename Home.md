# xemu Technical Wiki

This wiki documents how xemu's major systems work, how data moves through them, where performance cost is introduced, and how active development changes those paths.

It is intended to complement source code, issues, pull requests, and benchmark evidence rather than duplicate them. Architecture pages are written to remain useful after the PR that motivated them is closed.

## Start here

- [[Architecture]] — subsystem-oriented documentation and code ownership.
- [[Performance]] — how xemu performance work is measured and interpreted.
- [[Vulkan Performance|Vulkan-Performance]] — Vulkan renderer hot paths, caches, synchronization, and active investigations.

## Vulkan architecture and performance

The first documentation set follows three connected investigations:

```text
Measure and classify draw-path cost
        ↓
Shader binding and compilation
        ↓
Hide first-seen specialization with an ubershader
        ↓
Reduce vertex-upload synchronization/pass disruption where lifetime proof permits
```

- [[Shader Binding & Compilation|Vulkan-Shader-Binding-and-Compilation]]
- [[Ubershader & Hybrid Specialization|Vulkan-Ubershader-and-Hybrid-Specialization]]
- [[Vertex Uploads & Render-Pass Lifetime|Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]]

## Active research references

| Work | Role in the architecture | Current status |
| --- | --- | --- |
| [PR #68](https://github.com/Mainkill1/xemu/pull/68) | Classified shader-binding/module misses and first-seen compiler cost | Closed, unmerged diagnostic work; results remain useful evidence |
| [PR #71](https://github.com/Mainkill1/xemu/pull/71) | Ubershader fallback plus background specialization | Open draft / HOLD; not merge-ready |
| [PR #87](https://github.com/Mainkill1/xemu/pull/87) | Fresh-page direct vertex mirror writes with ordered fallback | Open draft / HOLD; not merge-ready |

Performance results on these pages are labeled with the source/head they came from. Historical measurements are evidence about a particular code state, not automatic claims about current `main`.

## Documentation rule

A page should answer **"How does xemu process this?"** before it answers **"What did this PR change?"**. For performance-sensitive systems, document cache identity, lifetime, ownership, thread boundaries, synchronization, fallback behavior, and the measurement that motivated the change.