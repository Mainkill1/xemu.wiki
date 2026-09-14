# PR #52 — Test the fork PR set on current upstream xemu

[PR #52](https://github.com/Mainkill1/xemu/pull/52)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `51963c7be5cccde2e4eb49690af3d178dde1f421` (`integration/upstream-open-prs`)
- **Reviewed head:** `51963c7be5cccde2e4eb49690af3d178dde1f421`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `586de4f32c11001c0abe072c3530236f1571b372`
- **Subsystem:** Testing / integration qualification

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** Test the fork PR set on current upstream xemu
- **Why it was attempted:** Full Release performance report, grouped XISO tables and per-run/per-test CSVs. Tested application source is 2af783f2a49774fd7477f6f1124916418390f259 ; subsequent commit 51963c7be5cccde2e4eb49690af3d178dde1f421 changes documentation/evidence only.
- **Current/final result:** Closed qualification branch: current-upstream testing exposed eight unresolved hash differences that were intentionally not auto-accepted.
- **Lesson:** A stacked fork PR set must be requalified on current upstream; output/hash differences are unresolved evidence, not automatic fixes or regressions.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `.github/workflows/build-tests.yml` | +30/-0 | CI/build/test automation used to qualify the PR. |
| `.github/workflows/build-xemu-win64-toolchain.yml` | +1/-1 | CI/build/test automation used to qualify the PR. |
| `.github/workflows/build.yml` | +5/-0 | CI/build/test automation used to qualify the PR. |
| `.github/workflows/bump-subproject-wraps.yml` | +1/-1 | CI/build/test automation used to qualify the PR. |
| `.github/workflows/release.yml` | +1/-1 | CI/build/test automation used to qualify the PR. |
| `.github/workflows/update-website.yml` | +1/-1 | CI/build/test automation used to qualify the PR. |
| `config_spec.yml` | +23/-0 | User-facing configuration/toggle schema for the behavior. |
| `hw/xbox/mcpx/apu/apu.c` | +19/-0 | MCPX APU worker, DSP/IRQ ownership, reset, and VMState lifecycle. |
| `hw/xbox/nv2a/debug.h` | +2/-0 | Diagnostic counters/tracing used to attribute the changed path. |
| `hw/xbox/nv2a/nv2a.c` | +64/-14 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/nv2a.h` | +2/-0 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/nv2a_int.h` | +7/-0 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/gl/renderer.h` | +1/-0 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/gl/reports.c` | +4/-1 | NV2A report/query bounds, queueing, retirement, or guest-memory publication. |
| `hw/xbox/nv2a/pgraph/gl/texture.c` | +84/-54 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/inline-elements.h` | +74/-0 | PGRAPH inline-packet capacity and atomic-mutation contract. |
| `hw/xbox/nv2a/pgraph/null/renderer.c` | +3/-1 | Renderer lifecycle, pending work, synchronization, or teardown ownership. |
| `hw/xbox/nv2a/pgraph/pgraph.c` | +218/-17 | Shared PGRAPH guest-state/method handling and renderer boundary. |
| `hw/xbox/nv2a/pgraph/pgraph.h` | +20/-1 | Shared PGRAPH state/interface declarations. |
| `hw/xbox/nv2a/pgraph/texture-layout.h` | +322/-0 | Shared texture byte-span, mip, and face-layout calculations. |
| `hw/xbox/nv2a/pgraph/texture.c` | +71/-74 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/texture.h` | +9/-28 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/thirdparty/gloffscreen/sdl.c` | +2/-0 | Owned SDL GL context/hidden-window creation and teardown. |
| `hw/xbox/nv2a/pgraph/vk/blit.c` | +8/-3 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/vk/buffer-size.h` | +74/-0 | Vulkan transient/staging/storage allocation and lifetime. |
| `hw/xbox/nv2a/pgraph/vk/buffer.c` | +257/-16 | Vulkan transient/staging/storage allocation and lifetime. |
| `hw/xbox/nv2a/pgraph/vk/display-reuse.h` | +74/-0 | Display-output reuse identity and invalidation contract. |
| `hw/xbox/nv2a/pgraph/vk/display.c` | +51/-16 | Display output ownership, reuse, or presentation transport. |
| `hw/xbox/nv2a/pgraph/vk/draw.c` | +192/-33 | Vulkan draw preparation/recording and the PR hot-path decision. |
| `hw/xbox/nv2a/pgraph/vk/failure-state.h` | +35/-0 | Failure injection/state contract used to prove transactional retry behavior. |
| `hw/xbox/nv2a/pgraph/vk/instance.c` | +29/-5 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/vk/mapped-memory.h` | +52/-0 | NV2A guest-visible state or backend translation path. |
| `hw/xbox/nv2a/pgraph/vk/renderer.c` | +3/-1 | Renderer lifecycle, pending work, synchronization, or teardown ownership. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +44/-4 | Renderer-owned state needed by the implementation. |
| `hw/xbox/nv2a/pgraph/vk/reports.c` | +12/-2 | NV2A report/query bounds, queueing, retirement, or guest-memory publication. |
| `hw/xbox/nv2a/pgraph/vk/shaders.c` | +55/-33 | Vulkan shader binding/module caches, descriptors, hybrid routing, and publication. |
| `hw/xbox/nv2a/pgraph/vk/surface.c` | +284/-86 | Surface ownership, overlap, readback, upload, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/texture-state.h` | +35/-0 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/texture.c` | +329/-133 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/vertex-staging.h` | +131/-0 | Vertex range calculation, upload, storage, or command-buffer lifetime path. |
| `hw/xbox/nv2a/pgraph/vk/vertex.c` | +130/-8 | Vertex range calculation, upload, storage, or command-buffer lifetime path. |
| `hw/xbox/nv2a/pramdac.c` | +3/-3 | NV2A clock/PLL state that affects PTIMER or display timing. |
| `hw/xbox/nv2a/ptimer.c` | +167/-39 | NV2A PTIMER counter, alarm, deadline, or interrupt semantics. |
| `include/qemu/lru.h` | +6/-2 | Generic LRU cache lookup/eviction fast path. |
| `include/qemu/timer.h` | +4/-0 | QEMU timer, deadline, or wakeup infrastructure. |
| `migration/savevm.c` | +19/-2 | Implementation/build/configuration path changed by this PR. |
| `scripts/archive-source.sh` | +1/-1 | Implementation/build/configuration path changed by this PR. |
| `scripts/performance/export-retail-cpu.ps1` | +67/-0 | Performance capture/processing automation used by qualification. |
| `scripts/performance/run-suite-with-tweaks.py` | +65/-0 | Performance capture/processing automation used by qualification. |
| `scripts/performance/verify-cpu-wait-config.py` | +42/-0 | Performance capture/processing automation used by qualification. |
| `tests/unit/meson.build` | +51/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/ptimer-test-stubs.c` | +13/-1 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-cpu-wait-config-receipt.py` | +25/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-lab-cpu-wait-config.py` | +49/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-lru-active.c` | +115/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-lru-full.c` | +238/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-gloffscreen.c` | +81/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-ptimer.c` | +640/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-texture.c` | +406/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-nv2a-vertex.c` | +164/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-qemu-poll-faults.py` | +130/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-qemu-poll-ready.py` | +81/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-qemu-poll.c` | +317/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-snapshot-lifecycle.py` | +218/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-buffer-size.c` | +66/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-display-reuse.c` | +89/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-failure-state.c` | +144/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-texture-state.c` | +86/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xemu-tweak-paths.py` | +202/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xemu-tweaks-config.cc` | +83/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/xbox-nv2a-ptimer-test-shim.h` | +81/-0 | Focused/regression validation for the implementation contract. |
| `tests/xbox/pgraph-inline-elements/Makefile` | +15/-0 | Focused/regression validation for the implementation contract. |
| `tests/xbox/pgraph-inline-elements/pgraph-inline-elements-test.c` | +76/-0 | Focused/regression validation for the implementation contract. |
| `ui/meson.build` | +4/-1 | Build registration for new/changed implementation or test units. |
| `ui/xemu-input.c` | +25/-0 | User-facing control or presentation integration. |
| `ui/xemu-input.h` | +1/-1 | User-facing control or presentation integration. |
| `ui/xemu-tweaks.c` | +38/-0 | User-facing control or presentation integration. |
| `ui/xemu-tweaks.h` | +43/-0 | User-facing control or presentation integration. |
| `ui/xemu.c` | +73/-2 | User-facing control or presentation integration. |
| `ui/xui/main-menu.cc` | +64/-1 | User-facing control or presentation integration. |
| `ui/xui/main-menu.hh` | +8/-0 | User-facing control or presentation integration. |
| `ui/xui/meson.build` | +1/-1 | Build registration for new/changed implementation or test units. |
| `ui/xui/win32-dxgi-present.cc` | +694/-0 | User-facing control or presentation integration. |
| `ui/xui/win32-dxgi-present.h` | +67/-0 | User-facing control or presentation integration. |
| `util/qemu-timer.c` | +212/-2 | QEMU timer, deadline, or wakeup infrastructure. |
| `subprojects/.gitignore` | +2/-2 | Implementation/build/configuration path changed by this PR. |
| `subprojects/json.wrap` | +0/-11 | Implementation/build/configuration path changed by this PR. |
| `subprojects/nlohmann_json.wrap` | +7/-0 | Implementation/build/configuration path changed by this PR. |
| `subprojects/packagefiles/0001-sdl3-windows-guard-partial-clipboard-window.patch` | +8/-0 | Implementation/build/configuration path changed by this PR. |
| `subprojects/sdl3.wrap` | +8/-6 | Implementation/build/configuration path changed by this PR. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Development/performance evidence] --> B[Ambiguous or moving reference] --> C[Review decision] --> D[Future work]
    end
    subgraph PR_52[PR #52]
        E[Development/performance evidence] --> F[PR #52 workflow rule] --> G[Stable/interpretable record] --> H[Future work]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “Test the fork PR set on current upstream xemu”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Closed qualification branch: current-upstream testing exposed eight unresolved hash differences that were intentionally not auto-accepted.

## Lesson learned

A stacked fork PR set must be requalified on current upstream; output/hash differences are unresolved evidence, not automatic fixes or regressions.

## Avoid repeating

Do not forward-port a pile of historical PRs and treat old results as current-main qualification. Isolate each difference before accepting it.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `./`
- `docs/performance/upstream-integration/`
- `docs/performance/upstream-release-ab/`
- `tests/xbox/pgraph-inline-elements/`

## Related architecture

- [[Performance-Methodology]]

**Related PRs referenced by this PR:**
- [PR #2](https://github.com/Mainkill1/xemu/pull/2)
- [PR #5](https://github.com/Mainkill1/xemu/pull/5)
- [PR #11](https://github.com/Mainkill1/xemu/pull/11)
- [PR #14](https://github.com/Mainkill1/xemu/pull/14)
- [PR #16](https://github.com/Mainkill1/xemu/pull/16)
- [PR #18](https://github.com/Mainkill1/xemu/pull/18)
- [PR #25](https://github.com/Mainkill1/xemu/pull/25)
- [PR #37](https://github.com/Mainkill1/xemu/pull/37)
- [PR #48](https://github.com/Mainkill1/xemu/pull/48)
- [PR #51](https://github.com/Mainkill1/xemu/pull/51)
- [PR #47](https://github.com/Mainkill1/xemu/pull/47)
- [PR #50](https://github.com/Mainkill1/xemu/pull/50)
