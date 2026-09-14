# Vulkan Submission and Resource Retirement

> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Submission architecture  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`  
> **State:** The synchronous route is source-confirmed. Its frame-time contribution is unmeasured.

<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_START -->
> **Vulkan throughput pages:** [[Overview|Vulkan-Throughput-Candidates]] · [[Submission & retirement|Vulkan-Submission-and-Resource-Retirement]] · [[Native presentation|Vulkan-Native-Presentation]] · [[Dynamic uniforms|Vulkan-Dynamic-Uniform-Descriptors]] · [[PVIDEO lifetime|Vulkan-PVIDEO-Resource-Lifetime]] · [[GPU-resident consumers|Vulkan-GPU-Resident-Surface-Consumers]] · [[Buffer placement|Vulkan-Adaptive-Buffer-Placement]]
<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_END -->

## Status

Current `pgraph_vk_finish()` submits recorded upload/draw work, waits for its fence, then immediately resets staging offsets, descriptor-set use, and temporary framebuffer state. Auxiliary one-time commands call `vkQueueWaitIdle()`.

Source seams:

- [`draw.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/draw.c)
- [`command.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/command.c)
- [`renderer.h`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/renderer.h)

## Why it matters

A finish may be required because the CPU needs a result. It may also happen only because xemu wants to reuse the same descriptor array, staging range, command buffer, query storage, or framebuffer immediately.

Those are different dependencies.

## Current path

```mermaid
flowchart TD
    A[Recorded upload and draw work] --> B[End rendering and command buffers]
    B --> C[Submit upload and draw batches]
    C --> D[Wait for submission fence]
    D --> E[Reset staging offsets]
    E --> F[Reset descriptor-set index]
    F --> G[Destroy temporary framebuffers]
    G --> H[Begin next batch]
```

`pgraph_vk_end_single_time_commands()` is stricter:

```mermaid
flowchart LR
    A[One-time command buffer] --> B[vkQueueSubmit]
    B --> C[vkQueueWaitIdle]
    C --> D[Caller continues]
```

## Candidate path

Retain batch-owned resources until their submission completes. Start later work with another available context instead of waiting only to recycle the first one.

```mermaid
flowchart TD
    A[Record batch N] --> B[Submit and receive completion ticket]
    B --> C[Keep batch N resources immutable]
    C --> D{Batch N result needed by CPU now?}
    D -->|Yes| E[Wait for required ticket]
    D -->|No| F[Record batch N+1 with free resources]
    F --> G[Poll completed tickets]
    G --> H[Retire descriptors, ranges, framebuffers and queries]
    E --> H
```

A fence ring or timeline semaphore can represent progress. The important change is ownership, not the specific primitive.

## What changes

- Submission no longer means immediate completion.
- Descriptor sets, staging ranges, framebuffers, queries, and referenced cache entries become batch-owned.
- Recycling happens after completion, not directly after `vkQueueSubmit()`.
- CPU-visible reports/readbacks still wait for the exact producer they depend on.

### Smaller probe

The current main uses one `vkQueueSubmit()` call with two submit batches and a binary semaphore between upload and draw work. A bounded probe can place both command buffers in one submit batch while retaining the final fence wait.

That tests submit-batch/semaphore overhead only. It does **not** test removal of CPU/GPU serialization.

## Required guard

A resource cannot be rewritten, reset, destroyed, or evicted until every submitted command that references it has completed.

This includes:

- staging bytes;
- descriptor sets and uniform offsets;
- framebuffers and image views;
- query indices and report queues;
- pipelines, textures, and surfaces referenced by the batch;
- command buffers and synchronization objects.

## Risks

- Reusing upload memory before the GPU consumes it.
- Evicting a pipeline or image still referenced by an older batch.
- Publishing report/readback data before its producer completes.
- Unbounded memory growth when retirement stalls.
- Teardown, reset, and snapshot paths stopping workers in the wrong order.
- Moving a wait to another function without increasing overlap.

## Evidence

```text
finish_calls{reason}
finish_wait_us{reason}
aux_queue_idle_us{reason}
batches_submitted
batches_in_flight_peak
resource_reuse_waits{resource_type}
retired_batches
staging_bytes_in_flight
GPU idle intervals
fixed-work CPU and frame p95/p99
```

The key comparison is **waits removed because resources were independently owned**, not fewer calls to a function named `finish`.

## How to test

1. Record two or three batches that upload visibly different data into the same logical resource.
2. Verify each draw observes its own version while several submissions are in flight.
3. Force descriptor exhaustion, staging growth, query rollover, framebuffer changes, cache eviction, and readback.
4. Exercise reset, renderer teardown, snapshot save/load, and device-loss/error paths.
5. Run Vulkan synchronization validation during correctness tests.
6. Compare an uninstrumented Release candidate using fixed guest progress and wait time by reason.

## Related

- [[Vulkan Throughput Candidates|Vulkan-Throughput-Candidates]]
- [[Color-Download Folding|Hot-Path-Vulkan-Color-Download-Folding]]
- [[Transient-Buffer Growth|Hot-Path-Vulkan-Transient-Buffer-Growth]]
- [[Vertex Uploads and Render-Pass Lifetime|Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]]
- [[Performance Methodology|Performance-Methodology]]
