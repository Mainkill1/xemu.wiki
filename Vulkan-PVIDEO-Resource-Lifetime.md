# Vulkan PVIDEO Resource Lifetime

> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Resource reuse and GPU conversion  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`  
> **State:** Repeated creation and synchronous upload behavior are source-confirmed. Workload impact is unmeasured.

<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_START -->
> **Vulkan throughput pages:** [[Overview|Vulkan-Throughput-Candidates]] · [[Submission & retirement|Vulkan-Submission-and-Resource-Retirement]] · [[Native presentation|Vulkan-Native-Presentation]] · [[Dynamic uniforms|Vulkan-Dynamic-Uniform-Descriptors]] · [[PVIDEO lifetime|Vulkan-PVIDEO-Resource-Lifetime]] · [[GPU-resident consumers|Vulkan-GPU-Resident-Surface-Consumers]] · [[Buffer placement|Vulkan-Adaptive-Buffer-Placement]]
<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_END -->

## Status

`upload_pvideo_image()` calls `create_pvideo_image()` on every overlay upload. The creation routine destroys resources when absent or dimensions differ, but it has no same-size early return before `vmaCreateImage()`, `vkCreateImageView()`, and `vkCreateSampler()`. The inspected routine also does not publish the new width/height.

The upload then converts packed YUY2-style guest data to RGBA on the CPU, copies the expanded pixels through a staging buffer, and ends with a one-time submission that waits for queue idle.

Source seam:

- [`display.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/display.c)

## Why it matters

PVIDEO-active workloads can pay for object creation, CPU conversion, doubled upload size, and a synchronous submission on every refresh.

This is sharply bounded and should be measured before larger presentation rewrites.

## Current path

```mermaid
flowchart TD
    A[PVIDEO upload] --> B[Create image]
    B --> C[Create image view]
    C --> D[Create sampler]
    D --> E[CPU YUY2 to RGBA conversion]
    E --> F[Flush staging memory]
    F --> G[Copy buffer to image]
    G --> H[Queue submit]
    H --> I[vkQueueWaitIdle]
```

## Candidate path

Treat this as two independent experiments.

```mermaid
flowchart TD
    A[PVIDEO state] --> B{Existing resource matches dimensions/format?}
    B -->|Yes| C[Reuse image, view and sampler]
    B -->|No| D[Replace resources once]
    C --> E{GPU conversion experiment enabled?}
    D --> E
    E -->|No| F[Reference CPU conversion and upload]
    E -->|Yes| G[Upload packed bytes]
    G --> H[Convert/sample during display composition]
    F --> I[Display batch]
    H --> I
```

### Stage 1: resource lifetime fix

- Return immediately when existing resources match.
- Replace resources only when dimensions/format actually change.
- Publish width/height only after successful creation.
- Clean up partial creation failures.

### Stage 2: GPU conversion

Upload packed video bytes and perform YUV-to-RGB conversion in the display shader or a preceding GPU pass. Merge the upload dependency into the display batch rather than using a separate queue-idle operation.

## What changes

Stage 1 removes repeated object creation. Stage 2 additionally removes the CPU pixel loop, reduces transfer bytes from expanded RGBA, and removes a dedicated synchronous submission.

## Required guard

- Input width, height, pitch, offset, and packed format match the selected resource plan.
- Color conversion, clamping, chroma interpretation, crop, scale, and color key remain correct.
- Resource replacement cannot destroy an image still used by an in-flight display batch.
- Dirty tracking determines whether a new upload is needed.

## Risks

- Treating a size match as proof that format or representation still matches.
- Reusing an object that an earlier command buffer still references.
- Visible rounding differences at color-key or conversion boundaries.
- Mishandling odd widths, unusual pitch, input/output crop, or overlay disable/enable.
- Measuring object-count reduction in a workload that rarely uses PVIDEO.

## Evidence

```text
pvideo_uploads
pvideo_image_creations
pvideo_view_creations
pvideo_sampler_creations
pvideo_replacements
CPU_conversion_us
packed_input_bytes
expanded_upload_bytes
pvideo_queue_idle_us
PVIDEO-active frame p95/p99
```

A constant-resolution sequence should produce many uploads but only one resource creation set.

## How to test

1. Run a long constant-resolution overlay sequence and verify stable resource counts.
2. Change resolution and confirm one replacement per real change.
3. Compare converted pixels for color-key edges, crop, scale, pitch, and chroma boundaries.
4. Toggle PVIDEO, resize, reset, restore snapshots, and destroy the renderer with work in flight.
5. Benchmark resource reuse separately from GPU conversion so their effects remain attributable.

## Related

- [[Vulkan Throughput Candidates|Vulkan-Throughput-Candidates]]
- [[Native Vulkan Presentation|Vulkan-Native-Presentation]]
- [[Submission and Resource Retirement|Vulkan-Submission-and-Resource-Retirement]]
- [[Vulkan Renderer|Vulkan-Renderer]]
