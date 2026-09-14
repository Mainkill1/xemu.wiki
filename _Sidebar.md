# xemu Technical Wiki

- [[Home]]

## Architecture

- [[Architecture]]
  - [[System Architecture|System-Architecture]]
  - [[Hardware Fidelity & Emulation Boundaries|Hardware-Fidelity-and-Emulation-Boundaries]]
  - **CPU & Execution**
    - [[CPU & vCPU Execution|CPU-and-vCPU-Execution]]
  - **Memory & Platform**
    - [[Memory & DMA|Memory-and-DMA]]
    - [[Platform & I/O|Platform-and-I-O]]
      - [[Board Management: SMBus, SMC & GPIO|Board-Management-SMBus-SMC-and-GPIO]]
      - [[MCPX APU & Audio|MCPX-APU-and-Audio]]
      - [[NVNet Networking|NVNet-Networking]]
      - [[USB, OHCI & XID Input|USB-OHCI-and-XID-Input]]
      - [[Firmware, Boot & ROM|Firmware-Boot-and-ROM]]
  - **Timing**
    - [[Clocks & Timers|Timing-Clocks-and-Timers]]
  - **Graphics / NV2A**
    - [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]
    - [[OpenGL Renderer|OpenGL-Renderer]]
    - [[Vulkan Renderer|Vulkan-Renderer]]
      - [[Shader Binding & Compilation|Vulkan-Shader-Binding-and-Compilation]]
      - [[Ubershader & Hybrid Specialization|Vulkan-Ubershader-and-Hybrid-Specialization]]
      - [[Vertex Uploads & Render-Pass Lifetime|Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]]
    - [[OpenGL vs Vulkan|Graphics-Backend-Comparison]]

## Performance

- [[Performance]]
  - [[Performance Methodology|Performance-Methodology]]
  - [[Debugging Lag & Hot Paths|Debugging-Lag-and-Hot-Path-Analysis]]
  - [[Debugging Tools & Commands|Debugging-Tools-and-Commands]]
<!-- PERFORMANCE_MECHANISMS_START -->
- [[Performance Optimization Catalog|Performance-Optimization-Catalog]]
  - [[Hot-Path Shortcuts|Hot-Path-Shortcuts]]
  - [[Using Performance Controls|Using-Performance-Controls]]
  - [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]]
  - **Guarded Bypasses**
    - [[Bulk Packet Processing|Hot-Path-PGRAPH-Bulk-Packet-Processing]]
    - [[Fast Fence Polling|Hot-Path-PGRAPH-Fast-Fence-Polling]]
    - [[Skip Unchanged Shader Work|Hot-Path-Vulkan-Unchanged-Shader-Work]]
    - [[Color-Download Folding|Hot-Path-Vulkan-Color-Download-Folding]]
    - [[Clean Texture Stages|Hot-Path-Vulkan-Clean-Texture-Stages]]
    - [[Unchanged Scanout|Hot-Path-Vulkan-Unchanged-Scanout]]
    - [[Windows Short Waits|Hot-Path-Windows-Short-Waits]]
    - [[Windows QPC Conversion|Hot-Path-Windows-QPC-Conversion]]
    - [[Native S3TC Upload|Hot-Path-OpenGL-Native-S3TC]]
    - [[PFIFO Constant Status Read|Hot-Path-PFIFO-Constant-Status-Read]]
  - **Caches & Prepared Work**
    - [[Shader Caching|Hot-Path-Vulkan-Shader-Caching]]
    - [[Texture Image/Sampler Separation|Hot-Path-Vulkan-Texture-Image-Sampler-Separation]]
    - [[Audio Attenuation Lookup|Hot-Path-Audio-Attenuation-Lookup]]
    - [[Prepared Voice Controls|Hot-Path-Audio-Prepared-Voice-Control]]
    - [[ADPCM Block Reuse|Hot-Path-Audio-ADPCM-Block-Reuse]]
    - [[Prepared Vertex Layout|Hot-Path-Vulkan-Prepared-Vertex-Layout]]
    - [[Surface Coverage Index|Hot-Path-Vulkan-Surface-Coverage-Index]]
    - [[Uniform Update Plans|Hot-Path-Vulkan-Uniform-Update-Plans]]
    - [[Precompiled Internal Shaders|Hot-Path-Vulkan-Precompiled-Internal-Shaders]]
  - **Structural & Resource Policies**
    - [[Bounded Vertex Uploads|Hot-Path-Vulkan-Bounded-Vertex-Uploads]]
    - [[Transient-Buffer Growth|Hot-Path-Vulkan-Transient-Buffer-Growth]]
    - [[Span-Based Audio Fetch|Hot-Path-Audio-Span-Based-Fetch]]
  - **Alternate Execution**
    - [[Hybrid Ubershader|Hot-Path-Vulkan-Hybrid-Ubershader]]
    - [[Mono Voice Resampling|Hot-Path-Audio-Mono-Resampling]]
<!-- PERFORMANCE_MECHANISMS_END -->
<!-- VCPU_SHORTCUT_CANDIDATES_START -->
- **vCPU / JIT Research**
  - [[vCPU Shortcut Candidates|vCPU-Shortcut-Candidates]]
  - **True Shortcuts**
    - [[Native Reciprocal Estimates|Hot-Path-vCPU-Native-Reciprocal-Estimates]]
    - [[Helper-Aware x87 Cache Retention|Hot-Path-vCPU-Helper-Aware-x87-Cache-Retention]]
    - [[Native SSE Arithmetic|Hot-Path-vCPU-Native-SSE-Arithmetic]]
    - [[FP Control-State Retention|Hot-Path-vCPU-FP-Control-State-Retention]]
    - [[REP MOVS RAM Chunks|Hot-Path-vCPU-REP-MOVS-RAM-Chunks]]
  - **Backend Optimizations**
    - [[Windows XMM Register Budget|vCPU-Windows-XMM-Register-Budget]]
    - [[x87 Comparison Flag Capture|vCPU-x87-Comparison-Flag-Capture]]
<!-- VCPU_SHORTCUT_CANDIDATES_END -->
  - [[Vulkan Performance|Vulkan-Performance]]

## Development

- [[Pull Request Lessons|Pull-Request-Lessons]]
- [[Development]]

---

[Repository](https://github.com/Mainkill1/xemu) · [Pull Requests](https://github.com/Mainkill1/xemu/pulls) · [Issues](https://github.com/Mainkill1/xemu/issues)

<!-- ASSUMPTION_SHORTCUTS_START -->
- **Assumption-Based Shortcut Research**
  - [[Validation Index|Assumption-Based-Shortcut-Validation]]
  - [[Shader Selection Epoch Trust|Hot-Path-Vulkan-Shader-Selection-Epoch-Trust]]
  - [[Frame-Scoped Texture Trust|Hot-Path-Vulkan-Frame-Scoped-Texture-Trust]]
  - [[Linear Audio Resampling|Hot-Path-Audio-Linear-Resampling]]
  - [[Direct Surface Sampling|Hot-Path-Vulkan-Direct-Surface-Sampling]]
  - [[Approximate Occlusion Reports|Hot-Path-Vulkan-Approximate-Occlusion-Reports]]
  - [[Recognized Poll-Loop Wait|Hot-Path-vCPU-Recognized-Poll-Loop-Wait]]
  - [[Deferred Direct-RAM Windows|Hot-Path-TCG-Direct-RAM-Read-Windows]]
<!-- ASSUMPTION_SHORTCUTS_END -->
