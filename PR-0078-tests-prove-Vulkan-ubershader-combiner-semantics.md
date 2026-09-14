# PR #78 — tests: prove Vulkan ubershader combiner semantics

[PR #78](https://github.com/Mainkill1/xemu/pull/78)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `7865142b10cd8a603384cd503a4714dd0243c5de` (`research/vulkan-ubershader-combiner-oracle`)
- **Reviewed head:** `7865142b10cd8a603384cd503a4714dd0243c5de`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `research/vulkan-ubershader-stage1` at `1801ac7dd01691502a56cbd944b2977c85e9e670`
- **Subsystem:** Vulkan shaders / pipelines

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** tests: prove Vulkan ubershader combiner semantics
- **Why it was attempted:** Observed problem: PR 68 established that synchronous first-seen shader and pipeline work can block a PGR2 draw. PR 70 removes repeated glslang work for known shaders, but an ubershader fallback must reproduce the existing combiner before it can safely cover unseen states. Suspected cause: The specialized generator has ordering rules that are easy to get subtly wrong: RGB and alpha read the same stage snapshot, writes alias in a defined order, mux reads pr…
- **Current/final result:** Closed validation branch: combiner semantics were exercised, but runtime ubershader selection intentionally remained disabled pending later GPU/integration proof.
- **Lesson:** A CPU-side combiner oracle and focused semantic tests can validate ubershader math before GPU integration; semantic equivalence is a separate gate from enabling runtime selection.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/ubershader-combiner-oracle.c` | +465/-0 | CPU semantic oracle used to prove admitted runtime combiner behavior. |
| `hw/xbox/nv2a/pgraph/vk/ubershader-combiner-oracle.h` | +44/-0 | CPU semantic oracle used to prove admitted runtime combiner behavior. |
| `tests/unit/meson.build` | +4/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-ubershader-combiner.c` | +1241/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest draw] --> B[Resolve shader state] --> C[Cache / compile / pipeline dependency] --> D[Draw]
    end
    subgraph PR_78[PR #78]
        E[Guest draw] --> F[PR #78 shader contract] --> G[Reuse / classify / fallback as proven] --> H[Draw]
    end
```

## What changed

ubershader-combiner-oracle.{h,c} : packed-control evaluator with snapshot/calculate/commit ordering and fail-closed finite checks. - test-xbox-vk-ubershader-combiner.c : literal goldens plus independent unpacked-state reference and deterministic matrices. - tests/unit/meson.build : links the oracle only into its focused test. Deliberately unchanged: psh.c , psh.h , Vulkan renderer sources, draw submission, shader selection, settings, and product build registration.

## Result

Closed validation branch: combiner semantics were exercised, but runtime ubershader selection intentionally remained disabled pending later GPU/integration proof.

## Lesson learned

A CPU-side combiner oracle and focused semantic tests can validate ubershader math before GPU integration; semantic equivalence is a separate gate from enabling runtime selection.

## Avoid repeating

Do not enable runtime fallback merely because oracle tests pass. Still require generated-GLSL/GPU differential output and renderer/shell integration proof.

## Docs / evidence

No dedicated docs/evidence path was identified from the PR file list or PR body. Use the linked PR discussion and commit history as the primary record.

## Related architecture

- [[Vulkan-Shader-Binding-and-Compilation]]
- [[Vulkan Renderer|Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #68](https://github.com/Mainkill1/xemu/pull/68)
- [PR #70](https://github.com/Mainkill1/xemu/pull/70)
- [PR #77](https://github.com/Mainkill1/xemu/pull/77)
- [PR #71](https://github.com/Mainkill1/xemu/pull/71)
