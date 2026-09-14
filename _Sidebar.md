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
<!-- HOTPATH_SHORTCUTS_START -->
  - [[Hot-Path Shortcuts|Hot-Path-Shortcuts]]
    - [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]]
    - **Command Processing**
      - [[Bulk Packet Processing|Hot-Path-PGRAPH-Bulk-Packet-Processing]]
      - [[Fast Fence Polling|Hot-Path-PGRAPH-Fast-Fence-Polling]]
    - **Vulkan Shaders**
      - [[Hybrid Ubershader|Hot-Path-Vulkan-Hybrid-Ubershader]]
      - [[Skip Unchanged Shader Work|Hot-Path-Vulkan-Unchanged-Shader-Work]]
      - [[Shader Caching|Hot-Path-Vulkan-Shader-Caching]]
    - **Vulkan Data Movement**
      - [[Color-Download Folding|Hot-Path-Vulkan-Color-Download-Folding]]
      - [[Bounded Vertex Uploads|Hot-Path-Vulkan-Bounded-Vertex-Uploads]]
      - [[Transient-Buffer Growth|Hot-Path-Vulkan-Transient-Buffer-Growth]]
    - **Texture & Display Reuse**
      - [[Clean Texture Stages|Hot-Path-Vulkan-Clean-Texture-Stages]]
      - [[Unchanged Scanout|Hot-Path-Vulkan-Unchanged-Scanout]]
    - **Host Timing**
      - [[Windows Short Waits|Hot-Path-Windows-Short-Waits]]
      - [[Windows QPC Conversion|Hot-Path-Windows-QPC-Conversion]]
    - **OpenGL**
      - [[Native S3TC Upload|Hot-Path-OpenGL-Native-S3TC]]
<!-- PREPARED_WORK_SIDEBAR_START -->
  - **Prepared Graphics State**
    - [[Texture Image & Sampler Separation|Hot-Path-Vulkan-Texture-Image-Sampler-Separation]]
    - [[Prepared Vertex Layouts|Hot-Path-Vulkan-Prepared-Vertex-Layout]]
    - [[Surface Coverage Index|Hot-Path-Vulkan-Surface-Coverage-Index]]
    - [[Uniform Update Plans|Hot-Path-Vulkan-Uniform-Update-Plans]]
    - [[Precompiled Internal Shaders|Hot-Path-Vulkan-Precompiled-Internal-Shaders]]
  - **Audio Preparation**
    - [[Attenuation Lookup|Hot-Path-Audio-Attenuation-Lookup]]
    - [[Prepared Voice Controls|Hot-Path-Audio-Prepared-Voice-Control]]
    - [[Span-Based Fetch|Hot-Path-Audio-Span-Based-Fetch]]
    - [[ADPCM Block Reuse|Hot-Path-Audio-ADPCM-Block-Reuse]]
    - [[Mono Resampling|Hot-Path-Audio-Mono-Resampling]]
  - **MMIO Research**
    - [[PFIFO Constant Status Read|Hot-Path-PFIFO-Constant-Status-Read]]
<!-- PREPARED_WORK_SIDEBAR_END -->
<!-- HOTPATH_SHORTCUTS_END -->
  - [[Vulkan Performance|Vulkan-Performance]]

## Development

- [[Pull Request Lessons|Pull-Request-Lessons]]
- [[Development]]

---

[Repository](https://github.com/Mainkill1/xemu) · [Pull Requests](https://github.com/Mainkill1/xemu/pulls) · [Issues](https://github.com/Mainkill1/xemu/issues)
