# Vulkan Adaptive Buffer Placement

> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Memory-placement policy  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`  
> **State:** Fixed allocation preferences are source-confirmed. Better placement is device/workload dependent and unmeasured.

<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_START -->
> **Vulkan throughput pages:** [[Overview|Vulkan-Throughput-Candidates]] · [[Submission & retirement|Vulkan-Submission-and-Resource-Retirement]] · [[Native presentation|Vulkan-Native-Presentation]] · [[Dynamic uniforms|Vulkan-Dynamic-Uniform-Descriptors]] · [[PVIDEO lifetime|Vulkan-PVIDEO-Resource-Lifetime]] · [[GPU-resident consumers|Vulkan-GPU-Resident-Surface-Consumers]] · [[Buffer placement|Vulkan-Adaptive-Buffer-Placement]]
<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_END -->

## Status

Current buffer setup uses two broad VMA policies:

- `AUTO_PREFER_HOST` with random host access for staging and the vertex-RAM mirror;
- `AUTO_PREFER_DEVICE` for index, inline-vertex, uniform, and compute buffers.

The source explicitly notes that rendering from the host-mapped vertex buffer is assumed and that a fallback is missing.

Source seam:

- [`buffer.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/buffer.c)

## Why it matters

Discrete GPUs and unified-memory systems reward different streaming strategies. One fixed preference can create avoidable transfers on one class or poor GPU fetch placement on another.

A VMA preference is not proof of the memory type actually selected. The first requirement is to record the real heap and flags.

## Current path

```mermaid
flowchart TD
    A[Buffer role] --> B{Current fixed policy}
    B -->|Vertex RAM and staging| C[AUTO_PREFER_HOST]
    B -->|Index, inline vertex, uniform, compute| D[AUTO_PREFER_DEVICE]
    C --> E[Use selected memory type]
    D --> E
    E --> F[Same policy on discrete and unified memory]
```

## Candidate path

Select a strategy from actual device memory properties and measured access patterns.

```mermaid
flowchart TD
    A[Inspect selected memory type and architecture] --> B{Memory model}
    B -->|Discrete| C[Device-local fetch buffers]
    C --> D[Stage changed ranges]
    B -->|Unified / suitable host-visible device-local| E[Mapped directly consumed buffers]
    E --> F[Avoid redundant staging copy]
    B -->|Unknown or unsupported| G[Current reference policy]
    D --> H[Measure total transfer and fetch cost]
    F --> H
    G --> H
```

## What changes

### Discrete-GPU experiment

Place frequently fetched vertex data in device-local memory and upload changed ranges. Compare explicit transfer cost with repeated GPU fetches from the currently selected vertex-memory type.

### Unified-memory experiment

Allow suitable index, inline-vertex, and uniform buffers to be consumed directly from mapped allocations. Remove the staging-to-device copy only when the selected memory type provides the required visibility and performance properties.

Capacity and placement remain separate. [[Transient-Buffer Growth|Hot-Path-Vulkan-Transient-Buffer-Growth]] answers how much storage exists, not where it should live.

## Required guard

- Record actual Vulkan memory flags and heap for every tested allocation.
- Preserve non-coherent flush/invalidate requirements.
- Keep uploaded/mapped bytes alive until submitted consumers complete.
- Respect alignment, usage flags, device-address requirements, and mapping limits.
- Fall back when the requested combination is unavailable.

## Risks

- Assuming `AUTO_PREFER_HOST` means system RAM or that `AUTO_PREFER_DEVICE` means inaccessible VRAM.
- Improving CPU writes while making GPU fetch slower, or the reverse.
- Removing staging on a non-coherent mapping without correct flushes.
- Adding permanent copies to a workload whose geometry rarely changes.
- Treating lower allocation size or lower transfer bytes as proof of better frame time.
- Applying one adapter's result to every memory architecture.

## Evidence

```text
buffer role
selected memory type index
HOST_VISIBLE / HOST_COHERENT / DEVICE_LOCAL flags
heap size and budget
CPU write bytes and time
staging-to-device bytes
GPU vertex-fetch or draw time
flush/invalidate calls
resource-reuse waits
fixed-work frame p95/p99 per adapter
```

## How to test

1. Add startup inventory for actual memory types selected by VMA.
2. Test discrete and unified-memory devices separately.
3. Use dynamic-update and long-lived-reuse workloads; their optimal policies may differ.
4. Compare reference, device-local-with-staging, and direct-mapped variants in the same Release build where practical.
5. Include ring wrap, buffer growth/replacement, snapshot restore, teardown, and memory-budget pressure.
6. Change defaults only with per-device capability and repeatable workload evidence.

## Related

- [[Vulkan Throughput Candidates|Vulkan-Throughput-Candidates]]
- [[Transient-Buffer Growth|Hot-Path-Vulkan-Transient-Buffer-Growth]]
- [[Bounded Vertex Uploads|Hot-Path-Vulkan-Bounded-Vertex-Uploads]]
- [[Submission and Resource Retirement|Vulkan-Submission-and-Resource-Retirement]]
- [[Vulkan Renderer|Vulkan-Renderer]]
