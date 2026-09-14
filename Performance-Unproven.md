# Performance - Unproven

Source-backed ideas whose useful or acceptable xemu runtime behavior has not yet been established.

> **Detailed-page rule:** every item below has its own technical write-up. Select the item name or **Open detailed write-up**. These subject pages are intentionally reached through this directory rather than being added individually to the sidebar.

[Audio (6)](#audio) · [PFIFO / MMIO (1)](#pfifo--mmio) · [Vulkan: state and prepared work (9)](#vulkan--state-and-prepared-work) · [Vulkan: throughput and residency (6)](#vulkan--throughput-and-residency) · [vCPU / TCG (9)](#vcpu--tcg)

Each detailed page records the source seam, current and proposed flow, required guards, risks, evidence, and qualification work. An item must not remain in this directory without a dedicated page.

## Audio

| Item | Type | What it tests | Detailed write-up |
| --- | --- | --- | --- |
| [[ADPCM Block Reuse|Hot-Path-Audio-ADPCM-Block-Reuse]] | Content-keyed reuse | Reuse decoded blocks when compressed bytes and decode state still match. | **[[Open detailed write-up →|Hot-Path-Audio-ADPCM-Block-Reuse]]** |
| [[Audio Attenuation Lookup|Hot-Path-Audio-Attenuation-Lookup]] | Finite-domain precomputation | Replace repeated attenuation `powf()` work with a verified 4,096-entry table. | **[[Open detailed write-up →|Hot-Path-Audio-Attenuation-Lookup]]** |
| [[Linear Audio Resampling|Hot-Path-Audio-Linear-Resampling]] | Approximate shortcut | Trade sinc quality for cheaper linear interpolation under an explicit audio policy. | **[[Open detailed write-up →|Hot-Path-Audio-Linear-Resampling]]** |
| [[Mono Voice Resampling|Hot-Path-Audio-Mono-Resampling]] | Specialized execution | Resample one mono stream and duplicate it only at the required stereo boundary. | **[[Open detailed write-up →|Hot-Path-Audio-Mono-Resampling]]** |
| [[Prepared Voice Controls|Hot-Path-Audio-Prepared-Voice-Control]] | Prepared-state optimization | Reuse decoded routing and coefficient inputs while preserving guest-memory authority. | **[[Open detailed write-up →|Hot-Path-Audio-Prepared-Voice-Control]]** |
| [[Span-Based Audio Fetch|Hot-Path-Audio-Span-Based-Fetch]] | Memory-loop restructuring | Resolve a bounded audio span once instead of translating each sample or ADPCM word. | **[[Open detailed write-up →|Hot-Path-Audio-Span-Based-Fetch]]** |

## PFIFO / MMIO

| Item | Type | What it tests | Detailed write-up |
| --- | --- | --- | --- |
| [[PFIFO Constant Status Read|Hot-Path-PFIFO-Constant-Status-Read]] | Assumption lock bypass | Return one value already modeled as constant without the general PFIFO mutex route. | **[[Open detailed write-up →|Hot-Path-PFIFO-Constant-Status-Read]]** |

## Vulkan — state and prepared work

| Item | Type | What it tests | Detailed write-up |
| --- | --- | --- | --- |
| [[Approximate Occlusion Reports|Hot-Path-Vulkan-Approximate-Occlusion-Reports]] | Approximate shortcut | Substitute a scoped guest visibility result instead of exact host query work. | **[[Open detailed write-up →|Hot-Path-Vulkan-Approximate-Occlusion-Reports]]** |
| [[Direct Surface Sampling|Hot-Path-Vulkan-Direct-Surface-Sampling]] | Copy-bypass shortcut | Sample a compatible rendered surface directly instead of copying it to another image. | **[[Open detailed write-up →|Hot-Path-Vulkan-Direct-Surface-Sampling]]** |
| [[Frame-Scoped Texture Trust|Hot-Path-Vulkan-Frame-Scoped-Texture-Trust]] | Approximate shortcut | Skip repeated same-frame texture validation for narrowly admitted bindings. | **[[Open detailed write-up →|Hot-Path-Vulkan-Frame-Scoped-Texture-Trust]]** |
| [[Precompiled Internal Shaders|Hot-Path-Vulkan-Precompiled-Internal-Shaders]] | Build-time preparation | Embed compatible SPIR-V for fixed xemu-owned shaders instead of compiling at runtime. | **[[Open detailed write-up →|Hot-Path-Vulkan-Precompiled-Internal-Shaders]]** |
| [[Prepared Vertex Layout|Hot-Path-Vulkan-Prepared-Vertex-Layout]] | Prepared-state optimization | Reuse structural vertex-layout work while keeping addresses and freshness live per draw. | **[[Open detailed write-up →|Hot-Path-Vulkan-Prepared-Vertex-Layout]]** |
| [[Shader Selection Epoch Trust|Hot-Path-Vulkan-Shader-Selection-Epoch-Trust]] | Assumption shortcut | Trust one complete selection generation instead of rechecking every dependency. | **[[Open detailed write-up →|Hot-Path-Vulkan-Shader-Selection-Epoch-Trust]]** |
| [[Surface Coverage Index|Hot-Path-Vulkan-Surface-Coverage-Index]] | Prepared index | Make definite no-overlap queries cheap without weakening exact positive checks. | **[[Open detailed write-up →|Hot-Path-Vulkan-Surface-Coverage-Index]]** |
| [[Texture Image / Sampler Separation|Hot-Path-Vulkan-Texture-Image-Sampler-Separation]] | Cache/ownership redesign | Separate pixel identity from sampler state so sampler-only changes do not duplicate images. | **[[Open detailed write-up →|Hot-Path-Vulkan-Texture-Image-Sampler-Separation]]** |
| [[Uniform Update Plans|Hot-Path-Vulkan-Uniform-Update-Plans]] | Prepared-state optimization | Use dirty summaries and prepared copy plans instead of scanning clean metadata. | **[[Open detailed write-up →|Hot-Path-Vulkan-Uniform-Update-Plans]]** |

## Vulkan — throughput and residency

| Item | Type | What it tests | Detailed write-up |
| --- | --- | --- | --- |
| [[Submission and Resource Retirement|Vulkan-Submission-and-Resource-Retirement]] | Submission architecture | Retire batch-owned resources after completion instead of waiting only to recycle them. | **[[Open detailed write-up →|Vulkan-Submission-and-Resource-Retirement]]** |
| [[Native Vulkan Presentation|Vulkan-Native-Presentation]] | Presentation architecture | Remove Vulkan-to-OpenGL synchronization and fallback readback/upload from presentation. | **[[Open detailed write-up →|Vulkan-Native-Presentation]]** |
| [[Dynamic Uniform Descriptors|Vulkan-Dynamic-Uniform-Descriptors]] | Descriptor architecture | Stop rewriting texture descriptors solely because ordinary uniform offsets changed. | **[[Open detailed write-up →|Vulkan-Dynamic-Uniform-Descriptors]]** |
| [[PVIDEO Resource Lifetime|Vulkan-PVIDEO-Resource-Lifetime]] | Resource reuse / GPU conversion | Avoid per-upload objects, CPU YUY2 conversion, and a separate synchronous upload. | **[[Open detailed write-up →|Vulkan-PVIDEO-Resource-Lifetime]]** |
| [[GPU-Resident Surface Consumers|Vulkan-GPU-Resident-Surface-Consumers]] | Coherency architecture | Avoid surface readback followed immediately by another GPU upload. | **[[Open detailed write-up →|Vulkan-GPU-Resident-Surface-Consumers]]** |
| [[Adaptive Buffer Placement|Vulkan-Adaptive-Buffer-Placement]] | Memory-placement policy | Select streaming and placement from the actual host memory architecture. | **[[Open detailed write-up →|Vulkan-Adaptive-Buffer-Placement]]** |

## vCPU / TCG

| Item | Type | What it tests | Detailed write-up |
| --- | --- | --- | --- |
| [[Direct-RAM Read Windows|Hot-Path-TCG-Direct-RAM-Read-Windows]] | Speculative memory shortcut | Validate a stable RAM window once and bypass repeated software-TLB work. | **[[Open detailed write-up →|Hot-Path-TCG-Direct-RAM-Read-Windows]]** |
| [[FP Control-State Retention|Hot-Path-vCPU-FP-Control-State-Retention]] | State-setup shortcut | Keep proven-valid host FP control state instead of reloading MXCSR after unrelated boundaries. | **[[Open detailed write-up →|Hot-Path-vCPU-FP-Control-State-Retention]]** |
| [[Helper-Aware x87 Cache Retention|Hot-Path-vCPU-Helper-Aware-x87-Cache-Retention]] | State-materialization shortcut | Keep cached x87 values across audited FP-independent helpers. | **[[Open detailed write-up →|Hot-Path-vCPU-Helper-Aware-x87-Cache-Retention]]** |
| [[Native Reciprocal Estimates|Hot-Path-vCPU-Native-Reciprocal-Estimates]] | Approximate ISA shortcut | Use host RCP/RSQRT estimate instructions instead of lane-wise mathematical helpers. | **[[Open detailed write-up →|Hot-Path-vCPU-Native-Reciprocal-Estimates]]** |
| [[Native SSE Arithmetic|Hot-Path-vCPU-Native-SSE-Arithmetic]] | Host-ISA shortcut | Emit selected guest SSE arithmetic directly under an explicit FP policy. | **[[Open detailed write-up →|Hot-Path-vCPU-Native-SSE-Arithmetic]]** |
| [[Recognized Poll-Loop Wait|Hot-Path-vCPU-Recognized-Poll-Loop-Wait]] | Guest-execution shortcut | Sleep on a proven side-effect-free wait loop instead of executing every iteration. | **[[Open detailed write-up →|Hot-Path-vCPU-Recognized-Poll-Loop-Wait]]** |
| [[REP MOVS RAM Chunks|Hot-Path-vCPU-REP-MOVS-RAM-Chunks]] | Memory shortcut | Execute bounded admitted RAM chunks instead of generic memory work per element. | **[[Open detailed write-up →|Hot-Path-vCPU-REP-MOVS-RAM-Chunks]]** |
| [[Windows XMM Register Budget|vCPU-Windows-XMM-Register-Budget]] | Backend optimization | Trade JIT entry/exit saves for a larger Win64 XMM allocator pool. | **[[Open detailed write-up →|vCPU-Windows-XMM-Register-Budget]]** |
| [[x87 Comparison Flag Capture|vCPU-x87-Comparison-Flag-Capture]] | Instruction-selection optimization | Test cheaper CF/PF/ZF capture than the current `PUSHF`/`POP` round trip. | **[[Open detailed write-up →|vCPU-x87-Comparison-Flag-Capture]]** |

## Lifecycle rule

```mermaid
flowchart LR
    A[Source-backed idea] --> B[Unproven]
    B -->|Real xemu runtime or PR evidence| C[Researched]
    C -->|Lands in current main| D[Implemented]
    C -->|Negative or HOLD result| C
```

A failed experiment stays **Researched** when it produced evidence. A source-only idea stays **Unproven** even when the code path looks expensive.

## Related

- [[Performance - Implemented|Performance-Implemented]]
- [[Performance - Researched|Performance-Researched]]
- [[Performance Methodology|Performance-Methodology]]
- [[Debugging Lag & Hot-Path Analysis|Debugging-Lag-and-Hot-Path-Analysis]]
- [[Using Performance Controls|Using-Performance-Controls]]
