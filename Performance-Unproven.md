# Performance - Unproven

The idea is source-backed and worth testing, but xemu runtime evidence has not yet established useful or acceptable behavior.

## Audio

| Mechanism | Type | Main effect |
| --- | --- | --- |
| [[ADPCM Block Reuse|Hot-Path-Audio-ADPCM-Block-Reuse]] | Content-keyed reuse | Retain decoded blocks across callbacks when encoded bytes and decode configuration still match. |
| [[Audio Attenuation Lookup|Hot-Path-Audio-Attenuation-Lookup]] | Finite-domain precomputation | Replace repeated attenuation powf calculations with an exhaustively checkable 4096-entry table. |
| [[Linear Audio Resampling|Hot-Path-Audio-Linear-Resampling]] | Approximate shortcut | Use cheaper linear interpolation as an explicit audio-quality tradeoff. |
| [[Mono Voice Resampling|Hot-Path-Audio-Mono-Resampling]] | Specialized execution | Resample one mono stream once, then duplicate it at the correct stereo boundary. |
| [[Prepared Voice Controls|Hot-Path-Audio-Prepared-Voice-Control]] | Prepared-state optimization | Reuse decoded routing and coefficient inputs while preserving fresh guest-memory authority. |
| [[Span-Based Audio Fetch|Hot-Path-Audio-Span-Based-Fetch]] | Memory-loop restructuring | Resolve bounded audio spans once instead of translating every sample or compressed word. |

## PFIFO / MMIO

| Mechanism | Type | Main effect |
| --- | --- | --- |
| [[PFIFO Constant Status Read|Hot-Path-PFIFO-Constant-Status-Read]] | Assumption lock bypass | Return one value already modeled as constant without the general PFIFO mutex path. |

## Vulkan

| Mechanism | Type | Main effect |
| --- | --- | --- |
| [[Approximate Occlusion Reports|Hot-Path-Vulkan-Approximate-Occlusion-Reports]] | Approximate shortcut | Substitute a scoped guest visibility result instead of exact host query work. |
| [[Direct Surface Sampling|Hot-Path-Vulkan-Direct-Surface-Sampling]] | Copy-bypass shortcut | Sample a compatible rendered surface directly instead of copying it to another image. |
| [[Frame-Scoped Texture Trust|Hot-Path-Vulkan-Frame-Scoped-Texture-Trust]] | Approximate shortcut | Skip repeated same-frame texture validation for narrowly admitted bindings. |
| [[Precompiled Internal Shaders|Hot-Path-Vulkan-Precompiled-Internal-Shaders]] | Build-time preparation | Embed compatible SPIR-V for fixed xemu-owned shaders instead of compiling them at runtime. |
| [[Prepared Vertex Layout|Hot-Path-Vulkan-Prepared-Vertex-Layout]] | Prepared-state optimization | Reuse structural vertex-layout work while keeping addresses, ranges and freshness live per draw. |
| [[Shader Selection Epoch Trust|Hot-Path-Vulkan-Shader-Selection-Epoch-Trust]] | Assumption shortcut | Trust one complete selection generation instead of rechecking many shader dependencies. |
| [[Surface Coverage Index|Hot-Path-Vulkan-Surface-Coverage-Index]] | Prepared index | Make definite no-overlap queries cheap without weakening exact positive checks. |
| [[Texture Image / Sampler Separation|Hot-Path-Vulkan-Texture-Image-Sampler-Separation]] | Cache/ownership redesign | Separate image identity from sampling state so sampler-only changes stop duplicating image work. |
| [[Uniform Update Plans|Hot-Path-Vulkan-Uniform-Update-Plans]] | Prepared-state optimization | Use dirty summaries and prepared copy plans instead of repeatedly scanning clean metadata. |

## vCPU / TCG

| Mechanism | Type | Main effect |
| --- | --- | --- |
| [[Direct-RAM Read Windows|Hot-Path-TCG-Direct-RAM-Read-Windows]] | Speculative memory shortcut | Validate a stable RAM window once and bypass repeated software-TLB work inside a narrow region. |
| [[FP Control-State Retention|Hot-Path-vCPU-FP-Control-State-Retention]] | State-setup shortcut | Keep proven-valid host FP control state instead of reloading MXCSR after unrelated boundaries. |
| [[Helper-Aware x87 Cache Retention|Hot-Path-vCPU-Helper-Aware-x87-Cache-Retention]] | State-materialization shortcut | Keep cached x87 values across audited FP-independent helpers instead of forcing canonical-state conversion. |
| [[Native Reciprocal Estimates|Hot-Path-vCPU-Native-Reciprocal-Estimates]] | Approximate ISA shortcut | Use host RCP/RSQRT estimate instructions instead of lane-wise mathematical helper work. |
| [[Native SSE Arithmetic|Hot-Path-vCPU-Native-SSE-Arithmetic]] | Host-ISA shortcut | Emit selected guest SSE arithmetic directly instead of helper execution under an explicit FP policy. |
| [[Recognized Poll-Loop Wait|Hot-Path-vCPU-Recognized-Poll-Loop-Wait]] | Guest-execution shortcut | Sleep on a proven side-effect-free wait loop instead of executing repeated load/compare/branch iterations. |
| [[REP MOVS RAM Chunks|Hot-Path-vCPU-REP-MOVS-RAM-Chunks]] | Memory shortcut | Execute bounded admitted RAM chunks natively instead of generic guest memory work per element. |
| [[Windows XMM Register Budget|vCPU-Windows-XMM-Register-Budget]] | Backend optimization | Trade JIT boundary saves for a larger Win64 XMM allocator pool and fewer dynamic spills. |
| [[x87 Comparison Flag Capture|vCPU-x87-Comparison-Flag-Capture]] | Instruction-selection optimization | Test cheaper capture of CF/PF/ZF than the current PUSHF/POP round trip. |

<!-- VULKAN_THROUGHPUT_UNPROVEN_START -->
## Vulkan throughput and residency

[[Vulkan Throughput Candidates|Vulkan-Throughput-Candidates]] groups six source-confirmed routes whose runtime value is not yet established.

| Candidate | Type | Work that may disappear |
| --- | --- | --- |
| [[Submission and Resource Retirement|Vulkan-Submission-and-Resource-Retirement]] | Submission architecture | Fence waits caused only by immediate resource reuse |
| [[Native Vulkan Presentation|Vulkan-Native-Presentation]] | Presentation architecture | Vulkan-to-OpenGL synchronization and fallback readback/upload |
| [[Dynamic Uniform Descriptors|Vulkan-Dynamic-Uniform-Descriptors]] | Descriptor architecture | Texture-descriptor rewrites caused only by uniform offsets |
| [[PVIDEO Resource Lifetime|Vulkan-PVIDEO-Resource-Lifetime]] | Resource reuse / GPU conversion | Per-upload objects, CPU conversion, and a separate upload wait |
| [[GPU-Resident Surface Consumers|Vulkan-GPU-Resident-Surface-Consumers]] | Representation/coherency architecture | Surface readback followed by GPU re-upload |
| [[Adaptive Buffer Placement|Vulkan-Adaptive-Buffer-Placement]] | Memory-placement policy | Transfers or fetch placement unsuited to the host memory architecture |

All six remain **Unproven** until release-build route evidence and fixed-work results exist.
<!-- VULKAN_THROUGHPUT_UNPROVEN_END -->

## Promotion rule

Move a candidate to **Researched** after it has real xemu runtime/PR evidence. Move it to **Implemented** only after the mechanism lands in `main`.

Do not promote a source-only idea because its local code path looks expensive.
