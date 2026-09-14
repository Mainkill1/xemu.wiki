# PR #77 — research: define Vulkan hybrid ubershader contracts

[PR #77](https://github.com/Mainkill1/xemu/pull/77)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `1801ac7dd01691502a56cbd944b2977c85e9e670` (`research/vulkan-ubershader-stage1`)
- **Reviewed head:** `1801ac7dd01691502a56cbd944b2977c85e9e670`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `5edff26383c6440da35bc92b9fca35f4a404b03b`
- **Subsystem:** Vulkan shaders / pipelines

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** define Vulkan hybrid ubershader contracts
- **Why it was attempted:** Observed problem: PR 68 showed that first-seen shader and graphics-pipeline work can block a PGR2 draw. PR 70 now removes repeated glslang work for known SPIR-V, but a cold unseen state still has no ready rendering path. Profiling evidence: PR 68 recorded 121 first-seen stage/source identities, 20 different-key/same-source repeats, and 463.419 ms aggregate glslang time. PR 70 addresses persisted and same-process source reuse. PR 71 addresses the later col…
- **Current/final result:** Closed/HOLD foundation: policy/control contracts were defined and tested while runtime fallback remained disabled for later integration.
- **Lesson:** Define hybrid routing policy, control ABI, retry metadata, and fail-closed admission as testable contracts before wiring a runtime fallback into the renderer hot path.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/hybrid-policy.c` | +215/-0 | Pure specialized/fallback/synchronous routing policy, retry, and backoff rules. |
| `hw/xbox/nv2a/pgraph/vk/hybrid-policy.h` | +128/-0 | Pure specialized/fallback/synchronous routing policy, retry, and backoff rules. |
| `hw/xbox/nv2a/pgraph/vk/ubershader-controls.c` | +228/-0 | Stable runtime-control ABI packing, validation, and fail-closed admission. |
| `hw/xbox/nv2a/pgraph/vk/ubershader-controls.h` | +71/-0 | Stable runtime-control ABI packing, validation, and fail-closed admission. |
| `include/qemu/lru.h` | +21/-0 | Generic LRU cache lookup/eviction fast path. |
| `tests/unit/meson.build` | +6/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-lru-active.c` | +130/-2 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-hybrid-policy.c` | +321/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-ubershader-controls.c` | +333/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest draw] --> B[Resolve shader state] --> C[Cache / compile / pipeline dependency] --> D[Draw]
    end
    subgraph PR_77[PR #77]
        E[Guest draw] --> F[PR #77 shader contract] --> G[Reuse / classify / fallback as proven] --> H[Draw]
    end
```

## What changed

ubershader-controls.{h,c} : explicit ABI, initial support predicate, fail-closed packer, and detailed rejection reasons. - hybrid-policy.{h,c} : pure route, bounded retry, unique-ticket, completion-metadata, and selection-epoch policy. It deliberately defines no placeholder pipeline key or executable-ready bit. - include/qemu/lru.h : exact read-only lookup that leaves ordering and counts unchanged. - Three focused unit-test paths plus Meson wiring. Main code paths: hw/xbox/nv2a/pgraph/vk/ , include/qemu/lru.h , tests/unit/ Commits: - 3cfabbd5d6 — noncreating exact LRU lookup - f8b50929ac — ubershader ABI and initial hybrid policy contracts -…

## Result

Closed/HOLD foundation: policy/control contracts were defined and tested while runtime fallback remained disabled for later integration.

## Lesson learned

Define hybrid routing policy, control ABI, retry metadata, and fail-closed admission as testable contracts before wiring a runtime fallback into the renderer hot path.

## Avoid repeating

Do not bury routing/ABI decisions inside renderer code or enable fallback before the generated-GLSL/GPU differential proof passes.

## Docs / evidence

No dedicated docs/evidence path was identified from the PR file list or PR body. Use the linked PR discussion and commit history as the primary record.

## Related architecture

- [[Vulkan-Shader-Binding-and-Compilation]]
- [[Vulkan Renderer|Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #78](https://github.com/Mainkill1/xemu/pull/78)
- [PR #68](https://github.com/Mainkill1/xemu/pull/68)
- [PR #70](https://github.com/Mainkill1/xemu/pull/70)
- [PR #71](https://github.com/Mainkill1/xemu/pull/71)
