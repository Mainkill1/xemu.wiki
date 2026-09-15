# Performance - Unproven

These source-backed candidates do not yet have accepted xemu runtime proof.

**Every row below opens a standalone technical reference page.** The subject page—not a PR—is the primary reference for the mechanism. Each page contains source seams, current and proposed flows, implementation or assembly sketches, invariants, pros/cons, evidence counters, and a qualification plan.

## Jump to a subsystem

[Audio](#audio) · [PFIFO / MMIO](#pfifo-mmio) · [Vulkan: state and prepared work](#vulkan-state-and-prepared-work) · [Vulkan: throughput and residency](#vulkan-throughput-and-residency) · [vCPU / TCG](#vcpu-tcg)

## Audio

| Item | Type | What it tests | Full technical reference |
| --- | --- | --- | --- |
| [ADPCM Block Reuse](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Audio-ADPCM-Block-Reuse) | Content-keyed decoded-block cache | Retain one or more decoded Xbox ADPCM blocks across sample callbacks when the encoded bytes and decode configuration still match. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Audio-ADPCM-Block-Reuse) |
| [Audio Attenuation Lookup](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Audio-Attenuation-Lookup) | Finite-domain exact precomputation | Replace repeated 12-bit attenuation powf calculations with an exhaustively verified 4,096-entry lookup table. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Audio-Attenuation-Lookup) |
| [Linear Audio Resampling](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Audio-Linear-Resampling) | Explicit quality/performance approximation | Use libsamplerate's linear converter instead of the current sinc converter under a clearly labeled audio-quality policy. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Audio-Linear-Resampling) |
| [Mono Voice Resampling](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Audio-Mono-Resampling) | Channel-specialized exact-path candidate | Resample a mono source as one channel and duplicate only after interpolation, instead of feeding two identical channels through a two-channel converter. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Audio-Mono-Resampling) |
| [Prepared Voice Controls](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Audio-Prepared-Voice-Control) | Prepared-state optimization | Decode voice routing, attenuation, format, and static filter inputs once per validated control-word version instead of repeatedly reading and transforming the same guest data. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Audio-Prepared-Voice-Control) |
| [Span-Based Audio Fetch](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Audio-Span-Based-Fetch) | Memory-loop restructuring | Resolve one bounded contiguous guest-memory span and one conversion kernel, then process many samples/ADPCM words instead of translating and dispatching each element. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Audio-Span-Based-Fetch) |

<!-- OPENGL_UNPROVEN_DIRECTORY_START -->
## OpenGL

Every row links to a standalone technical reference. The subject page—not a PR—is the primary design and qualification reference.

| Item | Type | What it tests | Full technical reference |
| --- | --- | --- | --- |
| [Native depth variant](OpenGL-Native-Depth-Variant) | Numerical/early-depth experiment | Remove custom fragment-depth writes for a narrowly admitted host-depth route. | [Open full page →](OpenGL-Native-Depth-Variant) |
| [Asynchronous display handoff](OpenGL-Asynchronous-Display-Handoff) | Host synchronization architecture | Replace CPU waits between render/display contexts with explicit GPU dependencies and slot lifetime. | [Open full page →](OpenGL-Asynchronous-Display-Handoff) |
| [Completed display reuse](OpenGL-Completed-Display-Reuse) | Retained-result shortcut | Reuse a completed composition when the complete source/scanout/PVIDEO key still matches. | [Open full page →](OpenGL-Completed-Display-Reuse) |
| [Uniform epoch tracking](OpenGL-Uniform-Epoch-Tracking) | Prepared-state shortcut | Skip reconstruction and GL uploads for program-local uniform groups that did not change. | [Open full page →](OpenGL-Uniform-Epoch-Tracking) |
| [GPU-downscaled readback](OpenGL-GPU-Downscaled-Readback) | Transfer-reduction optimization | Downscale to guest resolution before readback instead of discarding scaled pixels on the CPU. | [Open full page →](OpenGL-GPU-Downscaled-Readback) |
| [Persistent mapped geometry streaming](OpenGL-Persistent-Mapped-Geometry-Streaming) | Streaming-buffer architecture | Use retired mapped slices instead of repeated orphan/subdata uploads for admitted streams. | [Open full page →](OpenGL-Persistent-Mapped-Geometry-Streaming) |
| [Copy-image surface transfer](OpenGL-Copy-Image-Surface-Transfer) | Exact copy subset | Use direct image-data copy for representation-compatible surface-to-texture updates. | [Open full page →](OpenGL-Copy-Image-Surface-Transfer) |
| [Direct surface binding](OpenGL-Direct-Surface-Binding) | Copy-bypass shortcut | Sample the render surface directly when representation, version, lifetime, and feedback rules permit. | [Open full page →](OpenGL-Direct-Surface-Binding) |
| [Sampler objects](OpenGL-Sampler-Objects) | Sampling-state separation/cache | Reuse independent sampler state instead of mutating texture objects for every effective sampling change. | [Open full page →](OpenGL-Sampler-Objects) |
| [Render-state shadow](OpenGL-Render-State-Shadow) | State-call suppression | Issue blend/depth/stencil/raster/binding calls only when the effective per-context state changes. | [Open full page →](OpenGL-Render-State-Shadow) |
| [Deferred pooled occlusion queries](OpenGL-Deferred-Occlusion-Queries) | Query lifetime/scheduling | Pool exact query objects and defer blocking retrieval until guest ordering requires the value. | [Open full page →](OpenGL-Deferred-Occlusion-Queries) |
| [PVIDEO GPU conversion](OpenGL-PVIDEO-GPU-Conversion) | Resource reuse/GPU conversion | Reuse overlay storage and move packed YUV conversion into display composition. | [Open full page →](OpenGL-PVIDEO-GPU-Conversion) |
| [Cold shader stall avoidance](OpenGL-Cold-Shader-Stall-Avoidance) | Asynchronous/alternate execution | Overlap first-seen compile/link work or use a proven OpenGL fallback route. | [Open full page →](OpenGL-Cold-Shader-Stall-Avoidance) |

[Open the OpenGL candidate overview →](OpenGL-Performance-Candidates)
<!-- OPENGL_UNPROVEN_DIRECTORY_END -->

## PFIFO / MMIO

| Item | Type | What it tests | Full technical reference |
| --- | --- | --- | --- |
| [PFIFO Constant Status Read](https://github.com/Mainkill1/xemu/wiki/Hot-Path-PFIFO-Constant-Status-Read) | Current-model constant-response lock bypass | Return the value already modeled as constant for NV_PFIFO_RUNOUT_STATUS without taking the general PFIFO mutex, if access semantics and instrumentation remain intact. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-PFIFO-Constant-Status-Read) |

## Vulkan: state and prepared work

| Item | Type | What it tests | Full technical reference |
| --- | --- | --- | --- |
| [Approximate Occlusion Reports](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Approximate-Occlusion-Reports) | Title-scoped guest-result approximation | Avoid issuing and retrieving exact host occlusion counts by substituting a documented approximate guest result for workloads that only need a visibility hint. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Approximate-Occlusion-Reports) |
| [Direct Surface Sampling](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Direct-Surface-Sampling) | Guarded image-copy bypass | Sample a compatible rendered surface image directly instead of copying it into a separate texture image. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Direct-Surface-Sampling) |
| [Frame-Scoped Texture Trust](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Frame-Scoped-Texture-Trust) | Explicit stale-within-frame approximation | Validate an admitted RAM-backed texture on first use in a guest frame, then bypass further dirty-page, overlap, and content checks until the defined next validation boundary. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Frame-Scoped-Texture-Trust) |
| [Precompiled Internal Shaders](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Precompiled-Internal-Shaders) | Build-time preparation | Compile fixed xemu-owned GLSL during the build and embed compatible SPIR-V instead of invoking the runtime compiler at renderer initialization. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Precompiled-Internal-Shaders) |
| [Prepared Vertex Layout](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Prepared-Vertex-Layout) | Prepared structural draw state | Cache the attribute-format/layout plan across draws while still resolving current addresses, ranges, freshness, and provoking values per draw. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Prepared-Vertex-Layout) |
| [Shader Selection Epoch Trust](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Shader-Selection-Epoch-Trust) | Generation-based shader-selection shortcut | Replace repeated multi-category shader dependency inspection with one complete generation comparison, while leaving current uniforms and resources live. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Shader-Selection-Epoch-Trust) |
| [Surface Coverage Index](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Surface-Coverage-Index) | Conservative spatial metadata/index | Answer common no-overlap range queries without walking every surface, while retaining exact checks for positive or ambiguous cases. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Surface-Coverage-Index) |
| [Texture Image / Sampler Separation](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Texture-Image-Sampler-Separation) | Cache and ownership redesign | Separate texture pixel representation from sampling state so filter/address/border changes do not duplicate image allocations and uploads when the underlying host image can be shared. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Texture-Image-Sampler-Separation) |
| [Uniform Update Plans](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Uniform-Update-Plans) | Dirty-summary and prepared-copy optimization | Maintain compact dirty summaries and a shader-layout-specific copy plan so clean arrays are not rescanned and inactive uniform metadata is not reinterpreted on every update. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-Vulkan-Uniform-Update-Plans) |

## Vulkan: throughput and residency

| Item | Type | What it tests | Full technical reference |
| --- | --- | --- | --- |
| [Adaptive Buffer Placement](https://github.com/Mainkill1/xemu/wiki/Vulkan-Adaptive-Buffer-Placement) | Device-aware memory-placement policy | Choose mapped-direct versus staged device-local storage from actual Vulkan memory properties and measured access patterns instead of one fixed policy for unlike hosts. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Vulkan-Adaptive-Buffer-Placement) |
| [Dynamic Uniform Descriptors](https://github.com/Mainkill1/xemu/wiki/Vulkan-Dynamic-Uniform-Descriptors) | Descriptor architecture | Use dynamic offsets for ordinary VSH/PSH uniform buffers so changing constant offsets does not require rewriting unchanged texture descriptors or consuming another set. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Vulkan-Dynamic-Uniform-Descriptors) |
| [GPU-Resident Surface Consumers](https://github.com/Mainkill1/xemu/wiki/Vulkan-GPU-Resident-Surface-Consumers) | Representation/coherency architecture | Keep GPU-produced data on the GPU when the next consumer is also GPU-side, materializing guest RAM only at real CPU/device observation boundaries. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Vulkan-GPU-Resident-Surface-Consumers) |
| [Native Vulkan Presentation](https://github.com/Mainkill1/xemu/wiki/Vulkan-Native-Presentation) | Frontend/presentation architecture | Present the Vulkan-composed image through a Vulkan swapchain and Vulkan UI path, removing the requirement to synchronously expose each new output as an OpenGL texture. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Vulkan-Native-Presentation) |
| [PVIDEO Resource Lifetime](https://github.com/Mainkill1/xemu/wiki/Vulkan-PVIDEO-Resource-Lifetime) | Resource reuse plus GPU conversion | Stop recreating PVIDEO image/view/sampler objects on every upload, then test packed upload and GPU-side YUV conversion in the display batch. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Vulkan-PVIDEO-Resource-Lifetime) |
| [Submission and Resource Retirement](https://github.com/Mainkill1/xemu/wiki/Vulkan-Submission-and-Resource-Retirement) | Asynchronous batch ownership architecture | Decouple queue submission from immediate CPU completion and recycle descriptors, staging ranges, framebuffers, queries, and cache references only after the owning submission completes. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Vulkan-Submission-and-Resource-Retirement) |

## vCPU / TCG

| Item | Type | What it tests | Full technical reference |
| --- | --- | --- | --- |
| [Direct-RAM Read Windows](https://github.com/Mainkill1/xemu/wiki/Hot-Path-TCG-Direct-RAM-Read-Windows) | Speculative multi-access SoftMMU shortcut | Validate one stable RAM window for a recognized translated region and use direct host loads for several reads instead of repeating software-TLB preparation for each access. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-TCG-Direct-RAM-Read-Windows) |
| [FP Control-State Retention](https://github.com/Mainkill1/xemu/wiki/Hot-Path-vCPU-FP-Control-State-Retention) | Guarded host floating-point environment shortcut | Keep known-valid host FP control state across audited boundaries instead of broadly clearing the translator's knowledge and re-emitting MXCSR setup. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-vCPU-FP-Control-State-Retention) |
| [Helper-Aware x87 Cache Retention](https://github.com/Mainkill1/xemu/wiki/Hot-Path-vCPU-Helper-Aware-x87-Cache-Retention) | State-materialization bypass | Keep cached x87 temporaries live across explicitly audited FP-independent helpers instead of unconditionally converting them to canonical 80-bit guest state before every helper call. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-vCPU-Helper-Aware-x87-Cache-Retention) |
| [Native Reciprocal Estimates](https://github.com/Mainkill1/xemu/wiki/Hot-Path-vCPU-Native-Reciprocal-Estimates) | Approximate ISA-native shortcut | Emit host RCPPS/RCPSS/RSQRTPS/RSQRTSS estimates for the guest estimate instructions instead of lane-wise mathematical reciprocal and square-root/division helper work. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-vCPU-Native-Reciprocal-Estimates) |
| [Native SSE Arithmetic](https://github.com/Mainkill1/xemu/wiki/Hot-Path-vCPU-Native-SSE-Arithmetic) | Host-ISA direct-emission shortcut | Emit a narrowly admitted subset of guest SSE floating-point arithmetic directly instead of per-lane helper execution, under an explicit host FP-environment contract. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-vCPU-Native-SSE-Arithmetic) |
| [Recognized Poll-Loop Wait](https://github.com/Mainkill1/xemu/wiki/Hot-Path-vCPU-Recognized-Poll-Loop-Wait) | Guest-execution bypass with event wake | Recognize one exact side-effect-free guest polling loop and sleep the vCPU until the producing emulated event, interrupt, timer, invalidation, or deadline requires retrying the original loop. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-vCPU-Recognized-Poll-Loop-Wait) |
| [REP MOVS RAM Chunks](https://github.com/Mainkill1/xemu/wiki/Hot-Path-vCPU-REP-MOVS-RAM-Chunks) | Bounded guest-memory loop shortcut | For a narrow admitted forward non-overlapping RAM case, copy a bounded chunk natively instead of executing generic guest address/load/store/bookkeeping for every element. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/Hot-Path-vCPU-REP-MOVS-RAM-Chunks) |
| [Windows XMM Register Budget](https://github.com/Mainkill1/xemu/wiki/vCPU-Windows-XMM-Register-Budget) | Win64 JIT register-allocation optimization | Save selected nonvolatile XMM registers at the C-to-JIT boundary so TCG can allocate more than XMM0-XMM4 during translated execution and potentially reduce spills. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/vCPU-Windows-XMM-Register-Budget) |
| [x87 Comparison Flag Capture](https://github.com/Mainkill1/xemu/wiki/vCPU-x87-Comparison-Flag-Capture) | Host instruction-selection experiment | Replace the current COMISD/COMISS plus PUSHF/POP full-flag capture with a smaller sequence that extracts only CF, PF and ZF if it is measurably better on the target host. | [Open full page →](https://github.com/Mainkill1/xemu/wiki/vCPU-x87-Comparison-Flag-Capture) |

## Promotion rule

Move an item to **Researched** only after real xemu runtime, profiling, or PR evidence exists. Move it to **Implemented** only after the mechanism lands in current `main`.

A negative or failed experiment moves to **Researched**, because the result prevents repeated work.
