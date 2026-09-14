# PR #51 — Prepare the S-based release tree while preserving main history

[PR #51](https://github.com/Mainkill1/xemu/pull/51)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `dce89f5c12125cfb4a9416a666c84994da0981e2` (`release/eng-2026-523-stable-v2-final`)
- **Reviewed head:** `dce89f5c12125cfb4a9416a666c84994da0981e2`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `586de4f32c11001c0abe072c3530236f1571b372`
- **Subsystem:** Integration / release management

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** Prepare the S-based release tree while preserving main history
- **Why it was attempted:** Observed problem: The former workflow needed to expose a cumulative S release tree as a replacement for historical main while preserving Full-Speed history and excluding deferred experiments. Profiling evidence: The final-source campaign completed XISO, Morrowind, PGR2, resource, image, and cleanup collection. It found unfavorable Morrowind cadence on both renderers and unfavorable tail movement in several rows. Suspected cause: This PR is an ancestry/int…
- **Current/final result:** Closed historical integration/release tree; useful as qualification context, not as one acceptable review/merge unit.
- **Lesson:** Large integrated release trees are useful for system qualification but poor review units; preserve main and extract independently reviewable fixes/features from the aggregate branch.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `accel/tcg/cpu-exec-common.c` | +22/-0 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |
| `accel/tcg/cpu-exec.c` | +13/-38 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |
| `accel/tcg/cputlb.c` | +21/-74 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |
| `accel/tcg/internal-common.h` | +2/-23 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |
| `accel/tcg/tcg-runtime.h` | +0/-2 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |
| `config_spec.yml` | +5/-0 | User-facing configuration/toggle schema for the behavior. |
| `hw/xbox/mcpx/apu/apu.c` | +19/-0 | MCPX APU worker, DSP/IRQ ownership, reset, and VMState lifecycle. |
| `hw/xbox/nv2a/debug.h` | +1/-1 | Diagnostic counters/tracing used to attribute the changed path. |
| `hw/xbox/nv2a/nv2a.c` | +57/-41 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/nv2a.h` | +2/-0 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/nv2a_int.h` | +4/-0 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/gl/renderer.h` | +1/-1 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/gl/reports.c` | +2/-2 | NV2A report/query bounds, queueing, retirement, or guest-memory publication. |
| `hw/xbox/nv2a/pgraph/gl/shaders.c` | +0/-1 | Vulkan shader binding/module caches, descriptors, hybrid routing, and publication. |
| `hw/xbox/nv2a/pgraph/gl/surface.c` | +0/-2 | Surface ownership, overlap, readback, upload, or freshness path. |
| `hw/xbox/nv2a/pgraph/gl/texture.c` | +50/-54 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/glsl/psh.c` | +40/-18 | Specialized pixel-shader/combiner generation shared with fallback semantics. |
| `hw/xbox/nv2a/pgraph/inline-elements.h` | +27/-6 | PGRAPH inline-packet capacity and atomic-mutation contract. |
| `hw/xbox/nv2a/pgraph/null/renderer.c` | +3/-1 | Renderer lifecycle, pending work, synchronization, or teardown ownership. |
| `hw/xbox/nv2a/pgraph/pgraph.c` | +127/-97 | Shared PGRAPH guest-state/method handling and renderer boundary. |
| `hw/xbox/nv2a/pgraph/pgraph.h` | +5/-35 | Shared PGRAPH state/interface declarations. |
| `hw/xbox/nv2a/pgraph/polygon-offset.h` | +0/-68 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/profile.c` | +0/-134 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/texture-layout.h` | +322/-0 | Shared texture byte-span, mip, and face-layout calculations. |
| `hw/xbox/nv2a/pgraph/texture-state.h` | +0/-18 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/texture.c` | +71/-74 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/texture.h` | +9/-28 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/thirdparty/gloffscreen/sdl.c` | +2/-0 | Owned SDL GL context/hidden-window creation and teardown. |
| `hw/xbox/nv2a/pgraph/uniform-dirty.h` | +0/-33 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/uniform-source.h` | +0/-134 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/uniform-stage-update.h` | +0/-39 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/vk/bc-layout.h` | +0/-37 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/vk/blend-constants-cache.h` | +0/-64 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/vk/blit.c` | +8/-3 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/vk/buffer-size.h` | +74/-0 | Vulkan transient/staging/storage allocation and lifetime. |
| `hw/xbox/nv2a/pgraph/vk/buffer.c` | +84/-72 | Vulkan transient/staging/storage allocation and lifetime. |
| `hw/xbox/nv2a/pgraph/vk/command.c` | +4/-19 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/vk/display-reuse.h` | +74/-0 | Display-output reuse identity and invalidation contract. |
| `hw/xbox/nv2a/pgraph/vk/display.c` | +15/-57 | Display output ownership, reuse, or presentation transport. |
| `hw/xbox/nv2a/pgraph/vk/draw.c` | +135/-203 | Vulkan draw preparation/recording and the PR hot-path decision. |
| `hw/xbox/nv2a/pgraph/vk/failure-state.h` | +35/-0 | Failure injection/state contract used to prove transactional retry behavior. |
| `hw/xbox/nv2a/pgraph/vk/glsl.c` | +0/-1 | GLSL→SPIR-V compilation/module construction or backend shader integration. |
| `hw/xbox/nv2a/pgraph/vk/glsl.h` | +2/-32 | GLSL→SPIR-V compilation/module construction or backend shader integration. |
| `hw/xbox/nv2a/pgraph/vk/instance.c` | +0/-1 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/vk/mapped-memory.h` | +52/-0 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/vk/meson.build` | +0/-1 | Build registration for new/changed implementation or test units. |
| `hw/xbox/nv2a/pgraph/vk/perf.c` | +0/-394 | Diagnostic counters/tracing used to attribute the changed path. |
| `hw/xbox/nv2a/pgraph/vk/pipeline-cache-lifetime.h` | +0/-18 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/vk/renderer.c` | +3/-5 | Renderer lifecycle, pending work, synchronization, or teardown ownership. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +47/-160 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/vk/reports.c` | +12/-3 | NV2A report/query bounds, queueing, retirement, or guest-memory publication. |
| `hw/xbox/nv2a/pgraph/vk/shaders.c` | +96/-251 | Vulkan shader binding/module caches, descriptors, hybrid routing, and publication. |
| `hw/xbox/nv2a/pgraph/vk/surface.c` | +253/-159 | Surface ownership, overlap, readback, upload, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/texture-state.h` | +35/-0 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/texture.c` | +315/-357 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/vertex-staging.h` | +131/-0 | Vertex range calculation, upload, storage, or command-buffer lifetime path. |
| `hw/xbox/nv2a/pgraph/vk/vertex.c` | +87/-35 | Vertex range calculation, upload, storage, or command-buffer lifetime path. |
| `include/hw/core/cpu.h` | +1/-7 | Implementation/build/configuration path changed by this PR. |
| `include/qemu/compiler.h` | +0/-12 | Implementation/build/configuration path changed by this PR. |
| `include/qemu/lru.h` | +8/-27 | Generic LRU cache lookup/eviction fast path. |
| `include/qemu/timer.h` | +4/-11 | QEMU timer, deadline, or wakeup infrastructure. |
| `include/system/memory.h` | +0/-26 | Implementation/build/configuration path changed by this PR. |
| `include/system/physmem.h` | +0/-6 | Implementation/build/configuration path changed by this PR. |
| `include/tcg/tcg-op-common.h` | +0/-4 | Implementation/build/configuration path changed by this PR. |
| `migration/savevm.c` | +19/-2 | Implementation/build/configuration path changed by this PR. |
| `scripts/performance/export-retail-cpu.ps1` | +67/-0 | Performance capture/processing automation used by qualification. |
| `scripts/performance/run-suite-with-tweaks.py` | +65/-0 | Performance capture/processing automation used by qualification. |
| `scripts/performance/verify-cpu-wait-config.py` | +42/-0 | Performance capture/processing automation used by qualification. |
| `system/memory.c` | +15/-45 | Implementation/build/configuration path changed by this PR. |
| `system/physmem.c` | +45/-139 | Implementation/build/configuration path changed by this PR. |
| `target/i386/tcg/emit.c.inc` | +2/-2 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |
| `target/i386/tcg/translate.c` | +3/-15 | TCG/x86 translation, dispatch, TLB, or interrupt-boundary behavior. |
| `tcg/tcg-op.c` | +0/-19 | Implementation/build/configuration path changed by this PR. |
| `tests/unit/meson.build` | +24/-6 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-cpu-wait-config-receipt.py` | +25/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-lab-cpu-wait-config.py` | +49/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-lru-active.c` | +23/-2 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-lru-full.c` | +238/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-gloffscreen.c` | +81/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-ptimer.c` | +0/-2 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-texture.c` | +406/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-vertex.c` | +164/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-pgraph-texture-state.c` | +0/-40 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-pgraph-uniform-dirty.c` | +0/-135 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-pgraph-uniform-source.c` | +0/-254 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-qemu-poll-faults.py` | +130/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-qemu-poll-ready.py` | +81/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-qemu-poll.c` | +317/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-snapshot-lifecycle.py` | +218/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-bc-layout.c` | +0/-42 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-blend-constants.c` | +0/-143 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-buffer-size.c` | +66/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-display-reuse.c` | +89/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-failure-state.c` | +144/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-pipeline-lifetime.c` | +0/-102 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-texture-state.c` | +86/-0 | Focused/regression validation for the implementation contract. |
| `tests/xbox/pgraph-inline-elements/pgraph-inline-elements-test.c` | +25/-0 | Focused/regression validation for the implementation contract. |
| `ui/xemu.c` | +2/-0 | User-facing control or presentation integration. |
| `ui/xui/main-menu.cc` | +1/-0 | User-facing control or presentation integration. |
| `ui/xui/menubar.cc` | +17/-0 | User-facing control or presentation integration. |
| `util/qemu-timer-common.c` | +0/-4 | QEMU timer, deadline, or wakeup infrastructure. |
| `util/qemu-timer.c` | +212/-2 | QEMU timer, deadline, or wakeup infrastructure. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Development/performance evidence] --> B[Ambiguous or moving reference] --> C[Review decision] --> D[Future work]
    end
    subgraph PR_51[PR #51]
        E[Development/performance evidence] --> F[PR #51 workflow rule] --> G[Stable/interpretable record] --> H[Future work]
    end
```

## What changed

Preserve the cumulative accepted S tree and its included source PRs. - Add the historical ancestry-preparation commit without changing the product tree. - Exclude draft 37, 48, and deferred Full-Speed experiments. - Publish final-source build, XISO, retail, resource, visual, cleanup, and failure evidence. - Retain the current normalized upstream / baseline / main workflow instead of merging this proposal. Main code path: Historical release integration and ancestry; cumulative S product paths are listed in the preserved report. Commits: frozen S 208e4596832a1f949bd63822d5ddd962c4575067 ; preparation implementation dfe9aadf158af5e8808c109e5a48…

## Result

Closed historical integration/release tree; useful as qualification context, not as one acceptable review/merge unit.

## Lesson learned

Large integrated release trees are useful for system qualification but poor review units; preserve main and extract independently reviewable fixes/features from the aggregate branch.

## Avoid repeating

Do not merge or rebase a monolithic “S” tree as one patch or promote it to baseline without separating causal changes.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `./`
- `docs/performance/gloffscreen-lifecycle/`
- `docs/performance/gloffscreen-lifecycle/evidence/`
- `docs/performance/gloffscreen-lifecycle/evidence/morrowind/`
- `docs/performance/gloffscreen-lifecycle/evidence/pgr2/`
- `docs/performance/gloffscreen-lifecycle/evidence/xiso-new-known-failure/`
- `docs/performance/gloffscreen-lifecycle/evidence/xiso-opengl/`
- `docs/performance/gloffscreen-lifecycle/evidence/xiso-vulkan/`
- `docs/performance/lru-full-cache/`
- `docs/performance/paused-snapshot/`
- `docs/performance/stable-v2-final-head/`
- `docs/performance/stable-v2-final-head/images/`
- https://github.com/Mainkill1/xemu-perf-tests/blob/bdd9effed6dc4cc30677c3d88d09b27e7b5b597c/docs/pr-metrics-20260909/data/xemu-51.json

## Related architecture

- [[Performance-Methodology]]

**Related PRs referenced by this PR:**
- [PR #53](https://github.com/Mainkill1/xemu/pull/53)
- [PR #37](https://github.com/Mainkill1/xemu/pull/37)
- [PR #48](https://github.com/Mainkill1/xemu/pull/48)
- [PR #5](https://github.com/Mainkill1/xemu/pull/5)
- [PR #7](https://github.com/Mainkill1/xemu/pull/7)
- [PR #8](https://github.com/Mainkill1/xemu/pull/8)
- [PR #9](https://github.com/Mainkill1/xemu/pull/9)
- [PR #2](https://github.com/Mainkill1/xemu/pull/2)
- [PR #6](https://github.com/Mainkill1/xemu/pull/6)
- [PR #10](https://github.com/Mainkill1/xemu/pull/10)
- [PR #11](https://github.com/Mainkill1/xemu/pull/11)
- [PR #14](https://github.com/Mainkill1/xemu/pull/14)
