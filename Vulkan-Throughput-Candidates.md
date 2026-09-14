# Vulkan Throughput Candidates

> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]]  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`  
> **State:** The code paths exist. Their workload impact has not been measured in xemu.

These candidates target synchronization, descriptor churn, object lifetime, representation changes, and memory placement. They are broader than micro-optimizations and remain **Unproven** until release-build evidence exists.

<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_START -->
> **Vulkan throughput pages:** [[Overview|Vulkan-Throughput-Candidates]] · [[Submission & retirement|Vulkan-Submission-and-Resource-Retirement]] · [[Native presentation|Vulkan-Native-Presentation]] · [[Dynamic uniforms|Vulkan-Dynamic-Uniform-Descriptors]] · [[PVIDEO lifetime|Vulkan-PVIDEO-Resource-Lifetime]] · [[GPU-resident consumers|Vulkan-GPU-Resident-Surface-Consumers]] · [[Buffer placement|Vulkan-Adaptive-Buffer-Placement]]
<!-- VULKAN_THROUGHPUT_SUBJECT_LINKS_END -->

## Candidate map

| Candidate | Type | Work that may disappear | Existing overlap |
| --- | --- | --- | --- |
| [[Submission and Resource Retirement|Vulkan-Submission-and-Resource-Retirement]] | Submission architecture | Fence waits caused only by immediate object reuse | Extends [[Color-Download Folding|Hot-Path-Vulkan-Color-Download-Folding]] and [[Transient-Buffer Growth|Hot-Path-Vulkan-Transient-Buffer-Growth]] |
| [[Native Vulkan Presentation|Vulkan-Native-Presentation]] | Presentation architecture | Vulkan-to-OpenGL synchronization and fallback readback/upload | Distinct from [[Unchanged Scanout|Hot-Path-Vulkan-Unchanged-Scanout]] |
| [[Dynamic Uniform Descriptors|Vulkan-Dynamic-Uniform-Descriptors]] | Descriptor design | Texture-descriptor rewrites caused only by new uniform offsets | Distinct from [[Uniform Update Plans|Hot-Path-Vulkan-Uniform-Update-Plans]] |
| [[PVIDEO Resource Lifetime|Vulkan-PVIDEO-Resource-Lifetime]] | Resource reuse / GPU conversion | Per-upload image objects, CPU YUY2 conversion, separate upload wait | New |
| [[GPU-Resident Surface Consumers|Vulkan-GPU-Resident-Surface-Consumers]] | Coherency architecture | Surface readback followed by GPU re-upload | Extends [[Direct Surface Sampling|Hot-Path-Vulkan-Direct-Surface-Sampling]] |
| [[Adaptive Buffer Placement|Vulkan-Adaptive-Buffer-Placement]] | Memory policy | Transfers or poor fetch placement that do not fit the host memory architecture | Distinct from buffer capacity/growth policy |

## Promotion flow

```mermaid
flowchart LR
    A[Source-backed candidate] --> B[Cheap route counters]
    B --> C[Focused correctness test]
    C --> D[Release A/B with fixed guest progress]
    D -->|Useful evidence| E[Performance - Researched]
    D -->|No useful effect| F[Stop and record result]
    E -->|Lands in main| G[Performance - Implemented]
```

## Scope notes

- Combining the existing upload and draw command buffers into one submit batch is a **probe** inside the submission page, not a separate candidate.
- Suppressing host presentation is a **diagnostic mode** for measuring presentation cost, not a playable optimization.
- ARM64 build availability is a platform topic, not a performance mechanism. Any host-specific optimization still needs its own backend implementation and validation.
- Lower allocation size alone is not evidence of better performance. Capacity, placement, lifetime, and synchronization are separate questions.

## Shared evidence

Collect the same base signals for all six candidates:

```text
finish and queue-idle time by reason
command batches submitted and in flight
descriptor writes and descriptor-pressure finishes
upload and readback bytes by purpose
object creation/destruction counts
CPU preparation time
GPU idle gaps
fixed guest progress and p95/p99 frame time
```

## Related

- [[Performance - Unproven|Performance-Unproven]]
- [[Vulkan Renderer|Vulkan-Renderer]]
- [[Vulkan Performance|Vulkan-Performance]]
- [[Performance Methodology|Performance-Methodology]]
- [[Debugging Lag & Hot-Path Analysis|Debugging-Lag-and-Hot-Path-Analysis]]
