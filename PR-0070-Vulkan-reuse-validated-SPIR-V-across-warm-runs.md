# PR #70 — Vulkan: reuse validated SPIR-V across warm runs

[PR #70](https://github.com/Mainkill1/xemu/pull/70)

## Status

- **GitHub state:** Merged
- **Disposition at review:** Merged
- **Current head at review:** `982a6cd5eeec0ec82a2f9b18298b1cb5a0d82830` (`feature/vulkan-spirv-prewarm`)
- **Reviewed head:** `982a6cd5eeec0ec82a2f9b18298b1cb5a0d82830`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `42490a530168e5a12976cd7840b13bb1a6798f25`
- **Subsystem:** Vulkan shaders / pipelines

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** Vulkan: reuse validated SPIR-V across warm runs
- **Why it was attempted:** Observed problem: Vulkan shader-module misses synchronously generate GLSL, run glslang, create a Vulkan shader module, reflect uniforms, and then resume the blocked draw. Replaying a game after a fresh process repeats compiler work for sources already compiled in an earlier run. Profiling evidence: PR 68 measured 141 stage-module misses and 463.419 ms of aggregate glslang work in its PGR2 snapshot diagnostic. Twenty misses used different state keys but ge…
- **Current/final result:** Merged: qualified warm stage-module misses can reuse persisted SPIR-V and avoid glslang while preserving bounded cache/lifecycle rules.
- **Lesson:** Persist exact compiled SPIR-V artifacts across runs using stable source/compiler identity, but recreate device-owned Vulkan objects per renderer lifetime. Warm artifact reuse solves known shaders, not genuinely unseen specialization.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/glsl.c` | +215/-82 | GLSL→SPIR-V compilation/module construction or backend shader integration. |
| `hw/xbox/nv2a/pgraph/vk/glsl.h` | +1/-15 | GLSL→SPIR-V compilation/module construction or backend shader integration. |
| `hw/xbox/nv2a/pgraph/vk/meson.build` | +1/-0 | Build registration for new/changed implementation or test units. |
| `hw/xbox/nv2a/pgraph/vk/renderer.c` | +27/-4 | Renderer lifecycle, pending work, synchronization, or teardown ownership. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +18/-2 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/vk/shaders.c` | +264/-2 | Vulkan shader binding/module caches, descriptors, hybrid routing, and publication. |
| `hw/xbox/nv2a/pgraph/vk/spirv-prewarm.c` | +806/-0 | Shader generation, identity, cache, compilation, or publication path. |
| `hw/xbox/nv2a/pgraph/vk/spirv-prewarm.h` | +149/-0 | Shader generation, identity, cache, compilation, or publication path. |
| `hw/xbox/nv2a/pgraph/vk/uniform-layout.h` | +44/-0 | NV2A guest-visible state or backend translation path. |
| `tests/unit/meson.build` | +4/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-spirv-prewarm.c` | +945/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-uniform-layout.c` | +116/-0 | Focused/regression validation for the implementation contract. |
| `ui/xui/main-menu.cc` | +2/-1 | User-facing control or presentation integration. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest draw] --> B[Resolve shader state] --> C[Cache / compile / pipeline dependency] --> D[Draw]
    end
    subgraph PR_70[PR #70]
        E[Guest draw] --> F[PR #70 shader contract] --> G[Reuse / classify / fallback as proven] --> H[Draw]
    end
```

## What changed

Add a bounded SPIR-V artifact store keyed by shader stage, exact generated source, target environment, cache ABI, and effective compiler policy. - Use separate files for Vulkan 1.1/SPIR-V 1.3, Vulkan 1.2/SPIR-V 1.5, and Vulkan 1.3/SPIR-V 1.6, with distinct normal/debug identities selected from the active GPU. - Validate file layout, checksums, SPIR-V structure, stage, entry point, descriptors, and reflected-layout limits before admission. - Use indexed exact-source lookup, deterministic LRU eviction, and persisted hit recency. - Route cached and newly compiled SPIR-V through common fallible construction with complete uniform/push-constant cl…

## Result

Merged: qualified warm stage-module misses can reuse persisted SPIR-V and avoid glslang while preserving bounded cache/lifecycle rules.

## Lesson learned

Persist exact compiled SPIR-V artifacts across runs using stable source/compiler identity, but recreate device-owned Vulkan objects per renderer lifetime. Warm artifact reuse solves known shaders, not genuinely unseen specialization.

## Avoid repeating

Do not persist `VkShaderModule`/`VkPipeline` handles or assume persistent SPIR-V removes reflection, module creation, or pipeline creation.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `docs/performance/`
- `evidence/wiki-xiso-per-test/`
- https://github.com/Mainkill1/xemu-perf-tests/blob/main/docs/evidence/pr70-spirv-prewarm-20260910/current-main-qualification/tables/full-xiso.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/main/docs/evidence/pr70-spirv-prewarm-20260910/current-main-qualification/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/main/docs/evidence/pr70-spirv-prewarm-20260910/current-main-qualification/tables/improvement-comparisons.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/main/docs/evidence/pr70-spirv-prewarm-20260910/current-main-qualification/tables/retail-cells.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/main/docs/evidence/pr70-spirv-prewarm-20260910/current-main-qualification/tables/cache-proof.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/main/docs/evidence/pr70-spirv-prewarm-20260910/review-repair/README.md
- `docs/evidence/pr70-spirv-prewarm-20260910/current-main-qualification/tables/full-xiso.md`
- `docs/evidence/pr70-spirv-prewarm-20260910/current-main-qualification/REPORT.md`
- `docs/evidence/pr70-spirv-prewarm-20260910/current-main-qualification/tables/improvement-comparisons.md`
- `docs/evidence/pr70-spirv-prewarm-20260910/current-main-qualification/tables/retail-cells.md`
- `docs/evidence/pr70-spirv-prewarm-20260910/current-main-qualification/tables/cache-proof.md`
- `docs/evidence/pr70-spirv-prewarm-20260910/review-repair/README.md`

## Related architecture

- [[Vulkan-Shader-Binding-and-Compilation]]
- [[Vulkan Renderer|Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #68](https://github.com/Mainkill1/xemu/pull/68)
- [PR #71](https://github.com/Mainkill1/xemu/pull/71)
