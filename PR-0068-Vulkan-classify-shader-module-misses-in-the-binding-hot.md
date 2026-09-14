# PR #68 — Vulkan: classify shader-module misses in the binding hot path

[PR #68](https://github.com/Mainkill1/xemu/pull/68)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `1ba2c59ee69c6c909bd48b63290fa753ff5fe868` (`feature/vulkan-shader-binding-cache`)
- **Reviewed head:** `1ba2c59ee69c6c909bd48b63290fa753ff5fe868`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `f738796284d374f1cf22b05a6f5f643268fc8ab0`
- **Subsystem:** Vulkan shaders / pipelines

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** Vulkan: classify shader-module misses in the binding hot path
- **Why it was attempted:** A repeatable PGR2 snapshot frame spends 23.906–25.034 ms in pgraph vk bind shaders() and another 12.208–13.538 ms in vkCreateGraphicsPipelines() . This PR investigates and removes avoidable shader-binding work on current main one cause at a time.
- **Current/final result:** Closed diagnostic: the main reproduced hitch was classified as genuine first-seen shader work plus separate pipeline cost; the branch was evidence, not a merge candidate.
- **Lesson:** Shader-binding misses, stage-module misses, exact-source misses, glslang calls, and graphics-pipeline misses are different events. The reproduced primary hitch contained genuinely first-seen shader sources, so same-process deduplication alone could not solve it.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/debug.h` | +5/-0 | Diagnostic counters/tracing used to attribute the changed path. |
| `hw/xbox/nv2a/pgraph/vk/glsl.c` | +36/-2 | GLSL→SPIR-V compilation/module construction or backend shader integration. |
| `hw/xbox/nv2a/pgraph/vk/meson.build` | +1/-0 | Build registration for new/changed implementation or test units. |
| `hw/xbox/nv2a/pgraph/vk/renderer.c` | +22/-4 | Renderer lifecycle, pending work, synchronization, or teardown ownership. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +15/-0 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/vk/shader-identity.c` | +151/-0 | Shader generation, identity, cache, compilation, or publication path. |
| `hw/xbox/nv2a/pgraph/vk/shader-identity.h` | +66/-0 | Shader generation, identity, cache, compilation, or publication path. |
| `hw/xbox/nv2a/pgraph/vk/shaders.c` | +133/-2 | Vulkan shader binding/module caches, descriptors, hybrid routing, and publication. |
| `tests/unit/meson.build` | +3/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-shader-identity.c` | +103/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest draw] --> B[Resolve shader state] --> C[Cache / compile / pipeline dependency] --> D[Draw]
    end
    subgraph PR_68[PR #68]
        E[Guest draw] --> F[PR #68 shader contract] --> G[Reuse / classify / fallback as proven] --> H[Draw]
    end
```

## What changed

Current head: - Counts actual graphics stage-module misses and compiler invocations. - With XEMU VK SHADER IDENTITY TRACE enabled, compares exact generated GLSL bytes and stage after hash selection, so a forced hash collision cannot be classified as reuse. - Records the full state-key hash, source hash, source class, shader stage, profile frame, and separate GLSL generation, glslang compilation, Vulkan module creation, and reflection time. - Bounds retained identity data to 1,024 sources, 2 MiB of source text, and 4,096 records. Saturation is explicit. - Emits records once during shader-cache finalization; it performs no per-miss logging or…

## Result

Closed diagnostic: the main reproduced hitch was classified as genuine first-seen shader work plus separate pipeline cost; the branch was evidence, not a merge candidate.

## Lesson learned

Shader-binding misses, stage-module misses, exact-source misses, glslang calls, and graphics-pipeline misses are different events. The reproduced primary hitch contained genuinely first-seen shader sources, so same-process deduplication alone could not solve it.

## Avoid repeating

Do not call every pipeline or binding miss “shader compilation,” and do not add another cache until the exact missed layer and generated-source identity are measured.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `docs/performance/`
- https://github.com/Mainkill1/xemu-perf-tests/pull/23
- https://github.com/Mainkill1/xemu-perf-tests/blob/54739778eb0d7783fee35f911c462c6f41a11132/docs/evidence/pr68-shader-identity-20260910/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/e77436eb3f7084bd8e406e07ede7ec5f318d1e66/docs/evidence/pr68-shader-identity-20260910/classification/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/8a3b9eb50752866006cd9ee85003135bd666f4e0/docs/evidence/pr14-current-main-20260910/retail/pipeline-prepare/REPORT.md
- `docs/evidence/pr68-shader-identity-20260910/REPORT.md`
- `docs/evidence/pr68-shader-identity-20260910/classification/REPORT.md`
- `docs/evidence/pr14-current-main-20260910/retail/pipeline-prepare/REPORT.md`

## Related architecture

- [[Vulkan-Shader-Binding-and-Compilation]]
- [[Vulkan Renderer|Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]
