# Native Vulkan Presentation

> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Presentation architecture  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`  
> **State:** The Vulkan-to-OpenGL handoff is source-confirmed. Its cost has not been isolated in xemu.

<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_START -->
> **Vulkan throughput pages:** [[Overview|Vulkan-Throughput-Candidates]] · [[Submission & retirement|Vulkan-Submission-and-Resource-Retirement]] · [[Native presentation|Vulkan-Native-Presentation]] · [[Dynamic uniforms|Vulkan-Dynamic-Uniform-Descriptors]] · [[PVIDEO lifetime|Vulkan-PVIDEO-Resource-Lifetime]] · [[GPU-resident consumers|Vulkan-GPU-Resident-Surface-Consumers]] · [[Buffer placement|Vulkan-Adaptive-Buffer-Placement]]
<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_END -->

## Status

The Vulkan renderer exposes its result to an OpenGL-based frontend. Shared external memory avoids a CPU pixel copy when supported, but display composition still uses a synchronous one-time submission. The fallback path reads pixels to host memory and uploads them into an OpenGL texture.

Source seams:

- [`renderer.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/renderer.c)
- [`display.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/display.c)
- [`command.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/command.c)

## Why it matters

A modern GPU can finish guest rendering quickly and still be stalled by the route used to make the result presentable to the host window.

The fallback path adds a representation round trip. The shared path avoids that copy but still requires Vulkan work to be synchronously ready for OpenGL consumption.

## Current path

```mermaid
flowchart TD
    A[NV2A rendering in Vulkan] --> B[Vulkan display and PVIDEO composition]
    B --> C[One-time Vulkan submission]
    C --> D[vkQueueWaitIdle]
    D --> E{External-memory sharing available?}
    E -->|Yes| F[Expose shared image as OpenGL texture]
    E -->|No| G[Copy display image to host buffer]
    G --> H[glTexImage2D or glTexSubImage2D]
    F --> I[OpenGL frontend and UI]
    H --> I
    I --> J[Host window]
```

## Candidate path

Use Vulkan for scene output, display/PVIDEO composition, UI composition, and final swapchain presentation.

```mermaid
flowchart LR
    A[Vulkan scene] --> B[Vulkan scanout and overlay]
    B --> C[Vulkan UI composition]
    C --> D[Vulkan swapchain]
    D --> E[Present]
```

This is a frontend/backend integration change. It is not equivalent to adding a swapchain inside the renderer while the rest of the UI still owns an OpenGL texture.

## What changes

- The framebuffer interface no longer requires an OpenGL texture.
- Display image readiness can be expressed through Vulkan submission dependencies instead of a queue-wide idle.
- The host-copy route can disappear on a native Vulkan frontend.
- Resize, fullscreen, minimized-window, UI, and swapchain recreation become part of Vulkan ownership.

### Diagnostic before the rewrite

Add a laboratory mode that suppresses **host display production** while preserving guest flip, timing, and synchronization behavior.

This measures the cost of producing/presenting the host image. It is not a playable benchmark and must not remove guest pacing.

## Required guard

The candidate must preserve:

- guest flip and stall semantics;
- interlace and scanout offsets;
- PVIDEO composition and color keying;
- surface version ordering;
- frontend UI and overlays;
- resize/fullscreen/minimize behavior;
- swapchain loss and recreation;
- renderer reset and teardown ordering.

## Risks

- Measuring a no-display mode that also removes guest-visible pacing.
- Replacing one queue wait with a swapchain-acquire/present wait of equal cost.
- Splitting UI ownership between OpenGL and Vulkan without a complete synchronization contract.
- Holding framebuffer resources across resize or renderer recreation.
- Platform-specific window-system behavior producing different results.

## Evidence

```text
display_render_submits
display_queue_idle_us
host_copy_bytes
OpenGL texture upload bytes and CPU time
shared-presentation frames
host-copy frames
present/acquire wait time
renderer CPU time
fixed guest progress and frame p95/p99
```

Compare shared-GL, host-copy, no-host-display diagnostic, and minimal native-Vulkan prototype separately.

## How to test

1. Measure display composition and presentation cost with the existing two transports.
2. Run a fixed captured workload with host display production suppressed but guest timing intact.
3. Build a minimal native Vulkan presenter before porting every UI feature.
4. Test resize, fullscreen, interlaced output, scanout offsets, PVIDEO, UI composition, minimized windows, and resource recreation.
5. Use Release builds for timing and Vulkan validation builds for ownership/synchronization checks.

## Related

- [[Vulkan Throughput Candidates|Vulkan-Throughput-Candidates]]
- [[Unchanged Scanout|Hot-Path-Vulkan-Unchanged-Scanout]]
- [[Vulkan Renderer|Vulkan-Renderer]]
- [[OpenGL vs Vulkan|Graphics-Backend-Comparison]]
- [[Submission and Resource Retirement|Vulkan-Submission-and-Resource-Retirement]]
