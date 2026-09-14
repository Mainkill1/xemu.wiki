# PR #76 — Vulkan: fall back to host copy across presenter GPUs

[PR #76](https://github.com/Mainkill1/xemu/pull/76)

## Status

- **GitHub state:** Merged
- **Disposition at review:** Merged
- **Current head at review:** `a08c4d92916554f55f09231f525cda1f93b55129` (`fix/cross-gpu-host-copy`)
- **Reviewed head:** `a08c4d92916554f55f09231f525cda1f93b55129`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `fc8c5dec9c1aa18883e74b57937d7ec90fdea074`
- **Subsystem:** Vulkan renderer / presentation

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** Vulkan: fall back to host copy across presenter GPUs
- **Why it was attempted:** Selecting AMD for Vulkan on the dual-GPU Windows host left presentation on an NVIDIA OpenGL context. The release loaded AMD Vulkan and NVIDIA OpenGL drivers, activated both GPUs, and displayed a black guest image. The old path imported an AMD opaque Win32 allocation into an NVIDIA GL context.
- **Current/final result:** Merged: incompatible/cross-adapter Vulkan presentation can fall back to a bounded host-copy path instead of unsafe external-memory sharing.
- **Lesson:** Vulkan rendering and OpenGL presentation can live on incompatible adapters; external-memory sharing needs an explicit compatibility test and a bounded host-copy fallback.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/device-selection.c` | +25/-0 | Vulkan physical-device discovery, identity, selection, or reporting. |
| `hw/xbox/nv2a/pgraph/vk/device-selection.h` | +7/-0 | Vulkan physical-device discovery, identity, selection, or reporting. |
| `hw/xbox/nv2a/pgraph/vk/display.c` | +130/-21 | Display output ownership, reuse, or presentation transport. |
| `hw/xbox/nv2a/pgraph/vk/renderer.c` | +117/-3 | Renderer lifecycle, pending work, synchronization, or teardown ownership. |
| `hw/xbox/nv2a/pgraph/vk/renderer.h` | +12/-0 | Renderer-owned state needed by the implementation. |
| `tests/unit/test-xbox-vk-device-selection.c` | +48/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Renderer/display work] --> B[Choose/reuse host output] --> C[Presentation path] --> D[Displayed output]
    end
    subgraph PR_76[PR #76]
        E[Renderer/display work] --> F[PR #76 identity/ownership rule] --> G[Validated reuse/transport] --> H[Displayed output]
    end
```

## What changed

Add a pure shared-presentation compatibility helper and focused unit coverage. - Query the current GL device and driver UUIDs before selecting the shared path. - Require base and platform-specific GL external-memory extensions. - Copy the final composed Vulkan image through host-visible memory for mismatched adapters. - Preserve and restore GL pixel-unpack and pixel-buffer state around the host upload. - Report shared or host copy after renderer initialization. Main code path: hw/xbox/nv2a/pgraph/vk/device-selection. , renderer. , and display.

## Result

Merged: incompatible/cross-adapter Vulkan presentation can fall back to a bounded host-copy path instead of unsafe external-memory sharing.

## Lesson learned

Vulkan rendering and OpenGL presentation can live on incompatible adapters; external-memory sharing needs an explicit compatibility test and a bounded host-copy fallback.

## Avoid repeating

Do not assume a Vulkan image can be imported into whatever OpenGL context presents the window. Record the transport used in benchmarks.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/pull/29
- https://github.com/Mainkill1/xemu-perf-tests/blob/main/docs/evidence/pr76-cross-gpu-host-copy-20260911/REPORT.md
- `docs/evidence/pr76-cross-gpu-host-copy-20260911/REPORT.md`

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]
