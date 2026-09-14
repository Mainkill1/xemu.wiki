# Vulkan GPU-Resident Surface Consumers

> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Representation and coherency architecture  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`  
> **State:** The readback-then-upload route is source-confirmed. A safe GPU-only route is not implemented.

<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_START -->
> **Vulkan throughput pages:** [[Overview|Vulkan-Throughput-Candidates]] · [[Submission & retirement|Vulkan-Submission-and-Resource-Retirement]] · [[Native presentation|Vulkan-Native-Presentation]] · [[Dynamic uniforms|Vulkan-Dynamic-Uniform-Descriptors]] · [[PVIDEO lifetime|Vulkan-PVIDEO-Resource-Lifetime]] · [[GPU-resident consumers|Vulkan-GPU-Resident-Surface-Consumers]] · [[Buffer placement|Vulkan-Adaptive-Buffer-Placement]]
<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_END -->

## Status

Before updating the Vulkan vertex-RAM mirror, `pgraph_vk_update_vertex_ram_buffer()` downloads dirty surfaces overlapping the requested range into guest-visible RAM. It then copies those RAM bytes into the vertex buffer.

For GPU-produced data consumed next by the GPU, this can create a round trip.

Source seams:

- [`vertex.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/vertex.c)
- [`surface.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/surface.c)
- [`texture.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/texture.c)

## Why it matters

The guest memory contract requires correct bytes when the CPU observes them. It does not require every GPU-to-GPU dependency to pass through host RAM first.

## Current path

```mermaid
flowchart TD
    A[GPU renders surface] --> B[Surface is newest representation]
    B --> C[Download/convert surface to guest RAM]
    C --> D[Read guest RAM bytes]
    D --> E[Copy through vertex staging or mapped mirror]
    E --> F[GPU fetches vertex data]
```

Surface download may also include scaling, swizzle handling, or depth/stencil conversion.

## Candidate path

Track which representation contains the newest bytes and materialize only for the next real consumer.

```mermaid
flowchart TD
    A[GPU produces range] --> B[Mark GPU representation newest]
    B --> C{Next consumer}
    C -->|GPU texture| D[Use direct compatible image/view route]
    C -->|GPU vertex fetch| E[GPU transfer or compute conversion to vertex storage]
    C -->|Guest CPU read| F[Materialize guest RAM and wait]
    C -->|Unsupported interpretation| G[Use current readback route]
```

## What changes

- Guest RAM stops being the mandatory intermediate for GPU-only dependencies.
- Surface, RAM, texture, and vertex representations need explicit version/ownership state.
- CPU-visible reads remain synchronization boundaries.
- Unsupported formats or CPU-side preparation retain the reference path.

This is broader than [[Direct Surface Sampling|Hot-Path-Vulkan-Direct-Surface-Sampling]], which only targets a compatible surface used as a texture.

## Required guard

- The exact byte representation required by the consumer is known.
- Producer and consumer ranges, versions, formats, scale, swizzle, and component interpretation match.
- GPU ordering guarantees the producer is complete before the consumer reads.
- CPU-visible RAM is materialized before any guest CPU or device path reads it.
- Partial overlap and same-address resource reuse update the correct version state.

## Risks

- Returning the right pixels but the wrong guest byte layout.
- Missing a CPU observation boundary.
- Reusing a GPU resource after the same guest address was rebound.
- CPU-side vertex preparation reading stale RAM.
- Incorrect partial-range version tracking.
- Moving work to compute/transfer without reducing total cost.

## Evidence

```text
surface_readback_bytes{reason}
surface_readbacks_for_GPU_consumer
vertex_upload_bytes_after_surface_readback
GPU_to_GPU_materializations
CPU_materializations
reference_fallbacks{reason}
wait_us_for_CPU_visibility
fixed-work CPU/GPU/frame time
```

The important count is readback bytes whose next consumer is another GPU operation.

## How to test

1. Render known bytes into a surface and consume the range as vertex data.
2. Modify part of the range, consume it again, then read the final bytes from the guest CPU.
3. Exercise overlaps, page boundaries, scaling, swizzle, depth/stencil formats, and same-address resource reuse.
4. Include cases requiring CPU-side provoking values or conversions; they must fall back safely.
5. Run Vulkan validation and compare output/RAM hashes with the current route.
6. Measure an uninstrumented Release build only after the ownership model passes fault and lifecycle tests.

## Related

- [[Vulkan Throughput Candidates|Vulkan-Throughput-Candidates]]
- [[Direct Surface Sampling|Hot-Path-Vulkan-Direct-Surface-Sampling]]
- [[Color-Download Folding|Hot-Path-Vulkan-Color-Download-Folding]]
- [[Memory & DMA|Memory-and-DMA]]
- [[Vertex Uploads and Render-Pass Lifetime|Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]]
