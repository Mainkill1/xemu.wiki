# Vulkan Dynamic Uniform Descriptors

> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Descriptor architecture  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`  
> **State:** Descriptor coupling is source-confirmed. Runtime value is unmeasured.

<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_START -->
> **Vulkan throughput pages:** [[Overview|Vulkan-Throughput-Candidates]] · [[Submission & retirement|Vulkan-Submission-and-Resource-Retirement]] · [[Native presentation|Vulkan-Native-Presentation]] · [[Dynamic uniforms|Vulkan-Dynamic-Uniform-Descriptors]] · [[PVIDEO lifetime|Vulkan-PVIDEO-Resource-Lifetime]] · [[GPU-resident consumers|Vulkan-GPU-Resident-Surface-Consumers]] · [[Buffer placement|Vulkan-Adaptive-Buffer-Placement]]
<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_END -->

## Status

Ordinary vertex and fragment uniforms use non-dynamic uniform-buffer descriptors. A new uniform-buffer offset can require another descriptor set, and that update also rewrites the four texture/sampler bindings. Exhausting the set array can force `pgraph_vk_finish()`.

Ubershader controls already use `VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER_DYNAMIC`, and a control-only upload can reuse the prior set. That is a local precedent, not proof that the same design is best for all uniforms.

Source seams:

- [`shaders.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/shaders.c)
- [`renderer.h`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/nv2a/pgraph/vk/renderer.h)

## Why it matters

Changing shader constants should require new constant data. It should not automatically require rewriting texture descriptors that did not change.

## Current path

```mermaid
flowchart TD
    A[Uniform data changes] --> B[Append new UBO bytes]
    B --> C[New uniform-buffer offsets]
    C --> D[Allocate next descriptor set]
    D --> E[Write VSH UBO descriptor]
    E --> F[Write PSH UBO descriptor]
    F --> G[Rewrite four texture/sampler descriptors]
    G --> H[Advance descriptor-set index]
    H --> I{Set array exhausted?}
    I -->|Yes| J[pgraph_vk_finish and reset]
    I -->|No| K[Draw]
    J --> K
```

## Candidate path

Use dynamic offsets for ordinary vertex/fragment uniform buffers. Keep texture descriptors stable until texture state actually changes.

```mermaid
flowchart TD
    A[Uniform data changes] --> B[Append new UBO bytes]
    B --> C[Keep stable descriptor set]
    C --> D[Bind VSH and PSH dynamic offsets]
    D --> E[Draw]
    F[Texture binding changes] --> G[Update texture descriptor state]
    G --> C
```

## What changes

- VSH and PSH bindings become dynamic uniform-buffer descriptors.
- Descriptor identity no longer depends on each uniform offset.
- Texture descriptor updates are driven by texture changes, not ordinary constant changes.
- Uniform upload bytes remain; only descriptor reconstruction and pressure are targeted.

## Required guard

- Dynamic offsets satisfy `minUniformBufferOffsetAlignment`.
- Descriptor ranges remain valid at every offset.
- The backing buffer and uploaded bytes remain alive until the draw completes.
- Ring wrap or buffer replacement cannot overwrite in-flight constants.
- Pipeline layouts match the new descriptor types.
- Texture/sampler lifetimes remain independently tracked.

## Risks

- Using `VK_WHOLE_SIZE` or an oversized range with a nonzero dynamic offset.
- Reusing a descriptor set while a referenced texture was replaced or destroyed.
- Hiding descriptor pressure but moving the stall to uniform-buffer wrap.
- Increasing bind-time work enough to offset fewer descriptor writes.
- Mixing specialized and ubershader layouts incorrectly.

## Evidence

```text
uniform_uploads
uniform_upload_bytes
descriptor_sets_consumed
descriptor_writes_total
texture_descriptor_writes
texture_descriptor_writes_due_only_to_uniform_change
descriptor_pressure_finishes
dynamic_offset_binds
CPU draw-preparation time
```

The decisive signal is that texture-descriptor writes stop following uniform-only changes.

## How to test

1. Draw many objects with stable textures and changing vertex/fragment constants.
2. Verify output against the current descriptor route.
3. Force ring wrap, descriptor pressure, and backing-buffer replacement while earlier draws remain in flight.
4. Change textures, samplers, shader layouts, UBO sizes, and fragment route independently.
5. Run Vulkan validation and an uninstrumented Release A/B using fixed guest progress.

## Related

- [[Vulkan Throughput Candidates|Vulkan-Throughput-Candidates]]
- [[Uniform Update Plans|Hot-Path-Vulkan-Uniform-Update-Plans]]
- [[Hybrid Ubershader|Hot-Path-Vulkan-Hybrid-Ubershader]]
- [[Submission and Resource Retirement|Vulkan-Submission-and-Resource-Retirement]]
- [[Vulkan Renderer|Vulkan-Renderer]]
